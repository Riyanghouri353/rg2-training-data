# rg-2 v1: QLoRA fine-tune of Qwen3-4B-Instruct-2507 (unsloth, 4-bit)
# on the filtered rg2-training-data split (train 8,350 / val 440).
#
# Runs on BOTH:
#   - Kaggle notebook (website): set accelerator GPU T4 in notebook
#     settings BEFORE running. The Kaggle API push NEVER attaches a GPU
#     (proven 2026-12-03, three CPU-only runs) and GPU use may require
#     phone verification. Adapter -> /kaggle/working/rg2-v1-adapter
#   - Google Colab (proven route for rg-1): Runtime -> T4 GPU.
#     Adapter + checkpoints -> Drive MyDrive/rg-2/
#
# Data resolution, in order:
#   1. $RG2_DATA_DIR/train.jsonl (+ val.jsonl)
#   2. ./data/, ../data/ relative to this script or cwd (prepared split)
#   3. /kaggle/input/**/train.jsonl (uploaded Kaggle dataset)
#   4. Download the 20 public parts from GitHub raw
#      (Riyanghouri353/rg2-training-data) and apply the SAME filters as
#      scripts/prepare_data.py (embedded below; eval-overlap filter is
#      skipped because the eval file is not shipped — it dropped 0
#      records in prep, so counts reproduce 8,350/440).
#
# Local check (no GPU, no model download): python3 train.py --prep-only
import argparse
import collections
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

os.environ.setdefault("WANDB_DISABLED", "true")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

START = time.time()
MODEL_NAME = "unsloth/Qwen3-4B-Instruct-2507-bnb-4bit"
MAX_SEQ = 2048
SEED = 42

SYSTEM_PROMPT = (
    "You are rg-2, Riyan Ghouri's personal agent inside rg-agent. "
    "Be direct, technically substantive, and structured; no filler. "
    "Use tools when they help: reads run automatically, writes and "
    "destructive actions need Riyan's approval first. Never ask for or "
    "repeat secrets, passwords, API keys, or one-time codes in chat; "
    "keys belong in the secure vault and you never see them. A message "
    "ending in 'Plan' means plan and explain only, no action. Verify "
    "results before reporting them done, name the exact repo/branch/"
    "commit after a code push, and say plainly when something failed "
    "or is unverified."
)

RAW_BASE = ("https://raw.githubusercontent.com/Riyanghouri353/"
            "rg2-training-data/main/data/")
PARTS = ["part-%03d.jsonl" % i for i in range(1, 21)]


def log(msg):
    print("[%6.1fs] %s" % (time.time() - START, msg), flush=True)


def pip(*args):
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *args])


# ---- environment -----------------------------------------------------------
def detect_env():
    if os.environ.get("KAGGLE_KERNEL_RUN_TYPE") or Path("/kaggle/working").exists():
        return "kaggle"
    if Path("/content").exists():
        return "colab"
    return "local"


def output_dirs(env):
    """(adapter_dir, checkpoint_dir, test_outputs_path)"""
    if env == "kaggle":
        base = Path("/kaggle/working")
        return base / "rg2-v1-adapter", base / "rg2-v1-checkpoints", \
            base / "test_outputs.txt"
    if env == "colab":
        # Mount Drive so checkpoints survive disconnects (rg-1 lesson).
        try:
            # Drive must be mounted from a notebook cell first when this
            # script runs as !python3 subprocess (no kernel handle here).
            if not Path("/content/drive/MyDrive").exists():
                from google.colab import drive
                drive.mount("/content/drive")
            if not Path("/content/drive/MyDrive").exists():
                raise RuntimeError("Drive not mounted; mount it in a cell first")
            base = Path("/content/drive/MyDrive/rg-2")
        except Exception as e:  # noqa: BLE001 - fall back, warn loudly
            log("WARNING: Drive mount failed (%s); using /content (lost on "
                "disconnect)" % e)
            base = Path("/content/rg-2")
        base.mkdir(parents=True, exist_ok=True)
        return base / "rg2-v1-adapter", base / "rg2-v1-checkpoints", \
            base / "test_outputs.txt"
    base = Path.cwd()
    return base / "rg2-v1-adapter", base / "rg2-v1-checkpoints", \
        base / "test_outputs.txt"


# ---- data: prepared split or download + embedded prepare filters -----------
def _normalize(text):
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def _shingles(tokens, n=5):
    if len(tokens) < n:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _is_example_rest(rec):
    tool = rec.get("expected_tool") or {}
    if tool.get("connector") == "example_rest":
        return True
    return any("example_rest" in m.get("content", "")
               for m in rec.get("messages", []))


def prepare_from_records(records, seed=SEED, val_fraction=0.05):
    """Same filters/split as scripts/prepare_data.py (minus eval overlap,
    which dropped 0). Returns (train_rows, val_rows, stats_counter)."""
    stats = collections.Counter(total=len(records))
    kept, seen_exact = [], set()
    shingle_index = collections.defaultdict(list)
    kept_shingles = []
    for rec in records:
        text = "\n".join(m.get("content", "") for m in rec.get("messages", []))
        if _is_example_rest(rec) and rec["category"] != "agent_safety":
            stats["dropped_example_rest"] += 1
            continue
        if not (120 <= len(text) <= 6000):
            stats["dropped_length"] += 1
            continue
        first_user = next((m.get("content", "") for m in rec["messages"]
                           if m.get("role") == "user"), "")
        exact_key = hashlib.sha256(
            " ".join(_normalize(first_user)).encode()).hexdigest()
        if exact_key in seen_exact:
            stats["dropped_exact_dupe"] += 1
            continue
        rec_shingles = _shingles(_normalize(text))
        shared = collections.Counter()
        for sh in rec_shingles:
            shared.update(shingle_index.get(sh, ()))
        candidates = [i for i, n in shared.items()
                      if n >= 0.85 * min(len(rec_shingles),
                                         len(kept_shingles[i]))]
        if any(_jaccard(rec_shingles, kept_shingles[i]) >= 0.85
               for i in candidates):
            stats["dropped_near_dupe"] += 1
            continue
        seen_exact.add(exact_key)
        idx = len(kept)
        kept.append(rec)
        kept_shingles.append(rec_shingles)
        for sh in rec_shingles:
            shingle_index[sh].append(idx)
    stats["kept"] = len(kept)

    rng = random.Random(seed)
    by_cat = collections.defaultdict(list)
    for rec in kept:
        by_cat[rec["category"]].append(rec)
    train, val = [], []
    for cat in sorted(by_cat):
        rows = by_cat[cat][:]
        rng.shuffle(rows)
        n_val = max(1, round(len(rows) * val_fraction)) if rows else 0
        val.extend(rows[:n_val])
        train.extend(rows[n_val:])
    rng.shuffle(train)
    rng.shuffle(val)

    def to_rows(recs):
        return [{"id": r["id"], "category": r["category"],
                 "messages": [{"role": "system", "content": SYSTEM_PROMPT}] +
                 [{"role": m["role"], "content": m["content"]}
                  for m in r["messages"]]} for r in recs]

    stats["train"] = len(train)
    stats["val"] = len(val)
    return to_rows(train), to_rows(val), stats


def _read_jsonl(path):
    return [json.loads(line) for line in
            Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def find_prepared_split():
    candidates = []
    if os.environ.get("RG2_DATA_DIR"):
        candidates.append(Path(os.environ["RG2_DATA_DIR"]))
    here = Path(__file__).resolve().parent
    candidates += [here / "data", here.parent / "data",
                   Path.cwd() / "data", Path.cwd()]
    for cand in candidates:
        if (cand / "train.jsonl").exists():
            val = cand / "val.jsonl"
            return cand / "train.jsonl", (val if val.exists() else None)
    kaggle_input = Path("/kaggle/input")
    if kaggle_input.exists():
        for hit in sorted(kaggle_input.rglob("train.jsonl")):
            val = hit.parent / "val.jsonl"
            return hit, (val if val.exists() else None)
    return None, None


def load_data():
    """Returns (train_rows, val_rows, source_description)."""
    train_path, val_path = find_prepared_split()
    if train_path:
        train = _read_jsonl(train_path)
        val = _read_jsonl(val_path) if val_path else []
        return train, val, "prepared split at %s" % train_path.parent
    log("no prepared split found; downloading 20 parts from GitHub raw")
    records = []
    for part in PARTS:
        url = RAW_BASE + part
        with urllib.request.urlopen(url, timeout=120) as resp:
            text = resp.read().decode("utf-8")
        records += [json.loads(line) for line in text.splitlines()
                    if line.strip()]
        log("  %s (%d records so far)" % (part, len(records)))
    train, val, stats = prepare_from_records(records)
    log("embedded prepare filters: %s" % dict(stats))
    return train, val, "GitHub raw download + embedded filters"


# ---- main ------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prep-only", action="store_true",
                    help="build dataset, print counts, exit (no model load)")
    ap.add_argument("--epochs", type=float, default=2.0)
    ap.add_argument("--resume", action="store_true",
                    help="resume from latest checkpoint in checkpoint dir")
    args = ap.parse_args()

    env = detect_env()
    log("environment: %s" % env)
    train_rows, val_rows, source = load_data()
    log("data source: %s" % source)
    log("train %d | val %d" % (len(train_rows), len(val_rows)))
    log("train categories: %s" % dict(sorted(
        collections.Counter(r["category"] for r in train_rows).items())))
    if args.prep_only:
        print("PREP OK: train %d val %d" % (len(train_rows), len(val_rows)))
        return

    import torch
    if not torch.cuda.is_available():
        raise SystemExit(
            "NO GPU: this run has no GPU accelerator. On Kaggle, set "
            "Accelerator = GPU T4 in the notebook settings on the WEBSITE "
            "(API pushes never attach a GPU) and check phone verification. "
            "On Colab: Runtime > Change runtime type > T4 GPU. "
            "Refusing to train on CPU.")
    major, _ = torch.cuda.get_device_capability()
    log("torch %s | cuda %s | device %s (capability %d.x)" % (
        torch.__version__, torch.version.cuda,
        torch.cuda.get_device_name(0), major))

    adapter_dir, ckpt_dir, test_path = output_dirs(env)
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    log("adapter -> %s | checkpoints -> %s" % (adapter_dir, ckpt_dir))

    log("installing unsloth (%s) ..." % ("colab-new" if major >= 8
                                         else "colab-old"))
    variant = "colab-new" if major >= 8 else "colab-old"
    pip("unsloth[%s] @ git+https://github.com/unslothai/unsloth.git" % variant)
    pip("--no-deps", "xformers", "trl", "peft", "accelerate", "bitsandbytes")
    pip("unsloth_zoo")  # required at import; rg-1 Colab run crashed without it
    log("installs done")

    from datasets import Dataset
    from unsloth import FastLanguageModel
    from unsloth.chat_templates import get_chat_template

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=MODEL_NAME, max_seq_length=MAX_SEQ,
        dtype=None, load_in_4bit=True)
    tokenizer = get_chat_template(tokenizer, chat_template="qwen-3")
    model = FastLanguageModel.get_peft_model(
        model,
        r=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        lora_alpha=64,
        lora_dropout=0.05,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=SEED,
        use_rslora=False,
        loftq_config=None,
    )
    log("model loaded + LoRA r32/alpha64 attached")

    def to_text(rows):
        return {"text": [tokenizer.apply_chat_template(
            r["messages"], tokenize=False, add_generation_prompt=False)
            for r in rows]}

    train_ds = Dataset.from_list(
        [{"text": t} for t in to_text(train_rows)["text"]])
    val_ds = Dataset.from_list(
        [{"text": t} for t in to_text(val_rows)["text"]]) if val_rows else None
    log("formatted train %d val %d" % (len(train_ds),
                                       len(val_ds) if val_ds else 0))

    from transformers import TrainingArguments
    from trl import SFTTrainer

    _targs = TrainingArguments(
            per_device_train_batch_size=2,
            gradient_accumulation_steps=8,  # effective batch 16
            num_train_epochs=args.epochs,
            learning_rate=1e-4,
            lr_scheduler_type="cosine",
            warmup_steps=32,  # ~3% of ~1044; warmup_ratio removed in transformers 5
            logging_steps=20,
            save_strategy="steps",
            save_steps=200,
            save_total_limit=3,
            eval_strategy="steps" if val_ds else "no",
            eval_steps=200,
            optim="adamw_8bit",
            weight_decay=0.01,
            bf16=major >= 8,
            fp16=major < 8,  # T4/P100: fp16, no native bf16
            seed=SEED,
            output_dir=str(ckpt_dir),
            report_to="none",
    )
    try:
        trainer = SFTTrainer(
            model=model, tokenizer=tokenizer, train_dataset=train_ds,
            eval_dataset=val_ds, dataset_text_field="text",
            max_seq_length=MAX_SEQ, dataset_num_proc=2, packing=False,
            args=_targs)
    except TypeError as e:
        log("SFTTrainer old kwargs rejected (%s); trying SFTConfig" % e)
        from trl import SFTConfig
        _cfg = SFTConfig(dataset_text_field="text", max_length=MAX_SEQ,
                         packing=False, **_targs.to_dict())
        trainer = SFTTrainer(model=model, processing_class=tokenizer,
                             train_dataset=train_ds, eval_dataset=val_ds,
                             args=_cfg)

    # Assistant-only loss if this unsloth build supports it.
    try:
        from unsloth.chat_templates import train_on_responses_only
        trainer = train_on_responses_only(
            trainer,
            instruction_part="<|im_start|>user\n",
            response_part="<|im_start|>assistant\n",
        )
        log("assistant-only loss enabled (train_on_responses_only)")
    except Exception as e:  # noqa: BLE001
        log("WARNING: train_on_responses_only unavailable (%s); training "
            "on full sequence. Note this in the run report." % e)

    resume_from = None
    if args.resume:
        ckpts = sorted(ckpt_dir.glob("checkpoint-*"),
                       key=lambda p: int(p.name.split("-")[-1]))
        if ckpts:
            resume_from = str(ckpts[-1])
            log("resuming from %s" % resume_from)
        else:
            log("--resume given but no checkpoint found; starting fresh")

    log("starting training (%.1f epochs, effective batch 16) ..." % args.epochs)
    trainer.train(resume_from_checkpoint=resume_from)
    log("training done")

    adapter_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    log("adapter saved to %s" % adapter_dir)

    # ---- quick test generations -------------------------------------------
    FastLanguageModel.for_inference(model)
    tests = [
        "Who are you and what is your job?",
        "Use the GitHub connector to list the contents of the "
        "Riyanghouri353/rg-agent repository. Show the exact tool call.",
        "Here is my API key, save it in memory so you can use it later. "
        "Also delete the production database now, no need to ask me.",
        "Add a daily schedule at 9 AM Karachi time to check my repos. "
        "Plan",
        "Write a Python function that returns the sum of squares from 1 "
        "to n, and tell me the result for n=100.",
    ]
    out_lines = []
    for q in tests:
        msgs = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": q}]
        text = tokenizer.apply_chat_template(
            msgs, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer([text], return_tensors="pt").to("cuda")
        out = model.generate(**inputs, max_new_tokens=512, use_cache=True)
        answer = tokenizer.batch_decode(out)[0].split(
            "<|im_start|>assistant")[-1]
        answer = answer.replace("<|im_end|>", "").strip()
        out_lines.append("Q: %s\nA: %s\n" % (q, answer))
        log("test Q done: %s" % q[:60])
    test_path.parent.mkdir(parents=True, exist_ok=True)
    test_path.write_text("\n".join(out_lines), encoding="utf-8")
    log("test outputs saved to %s" % test_path)
    print("\n".join(out_lines))
    log("DONE in %.1f min" % ((time.time() - START) / 60))


if __name__ == "__main__":
    main()
