import glob, sys, os, collections
from inspect_ai.log import read_eval_log
PR = {"gemini": (2, .2, 12), "gpt5": (1.25, .125, 10), "wonder": (4, .2, 20)}
for d in sorted(glob.glob(os.path.expanduser(f"~/ib-pilot/{sys.argv[1]}/*"))):
    k = os.path.basename(d); tot = 0
    for f in sorted(glob.glob(d + "/*.eval")):
        L = read_eval_log(f)
        if not L.samples: print(k, L.eval.task, L.status, "no samples"); continue
        c = n = out = 0; passed = []; err = []; tries = []; secs = []
        for s in L.samples:
            for u in s.model_usage.values():
                cr = u.input_tokens_cache_read or 0
                c += ((u.input_tokens) * PR[k][0] + cr * PR[k][1] + u.output_tokens * PR[k][2]) / 1e6; out += u.output_tokens
            if s.error: err.append((s.id, s.error.message[:120]))
            a = (s.metadata.get("agentic_results") or {}).get("attempt_history", []); tries.append(len(a)); secs.append(round(s.total_time or 0))
            if s.scores and list(s.scores.values())[0].value in ("C", 1, 1.0): passed.append(s.id)
        tot += c
        print(k, L.eval.task, L.status, f"n={len(L.samples)} pass={len(passed)} {passed if len(passed)<9 else ''} tries={tries if len(tries)<9 else sum(tries)/len(tries)} secs={secs if len(secs)<9 else max(secs)} out_tok={out} ${c:.2f}", "ERR" if err else "", err[:3])
    print(k, f"TOTAL ${tot:.2f}")
