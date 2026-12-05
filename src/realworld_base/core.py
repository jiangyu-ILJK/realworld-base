"""Realworld Base — 最小 LWM 核心（可封装、可演进）

只包含四件事：
  Gate     有效性门控（非平凡 / 训练全对 / 留出达标）
  Budget   探测预算（d_min → 要几个样本）
  State    持久状态（能力 / 预算 / 结果 / 缺口）
  Agent    发现→课程→求解的循环
"""

import json
import math
import os

__version__ = "0.2.0"


class Gate:
    """有效性门控：训练全对 + 留出 ≥ 阈值 + 标签非平凡"""

    def __init__(self, min_held=0.9, train_exact=True):
        self.min_held = min_held
        self.train_exact = train_exact

    def evaluate(self, train, held):
        """train/held: [(label, pred)]；返回 (ok, reason)"""
        labels = {lab for lab, _ in train}
        if len(labels) < 2:
            return False, "标签只有一类（平凡）"
        tr = sum(1 for lab, pred in train if lab == pred) / max(1, len(train))
        if self.train_exact and tr < 1.0:
            return False, "训练未全对（%.2f）" % tr
        te = sum(1 for lab, pred in held if lab == pred) / max(1, len(held))
        if te < self.min_held:
            return False, "留出 %.2f < %.2f" % (te, self.min_held)
        return True, "通过（留出 %.2f）" % te

    def pick(self, candidates):
        """candidates: [(name, train, held)]；返回第一个通过的"""
        for name, train, held in candidates:
            ok, why = self.evaluate(train, held)
            if ok:
                return name, why
        return None, "无候选通过"


def predict_budget(d_min, conf=0.05, cap=32):
    """最小分歧率 → 需要几个探测（保守）"""
    if d_min >= 1.0:
        return 1
    n = math.ceil(math.log(conf) / math.log(d_min))
    return max(1, min(cap, n))


class State:
    """持久状态；任何模态共用一份"""

    def __init__(self, path):
        self.path = path
        self.data = {"lwm": "RealworldBase", "version": __version__,
                     "modalities": {}, "gaps": {}}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=1)

    def entry(self, modality):
        return self.data["modalities"].setdefault(
            modality, {"discovered": False, "capabilities": None,
                       "budget": None, "results": [], "errors": []})

    def gap(self, task, verdict, evidence, repair=None):
        self.data["gaps"][task] = {"verdict": verdict, "evidence": evidence,
                                   "repair": repair,
                                   "resolved": repair is not None}

    def resolve_gap(self, task, repair):
        if task in self.data["gaps"]:
            self.data["gaps"][task]["repair"] = repair
            self.data["gaps"][task]["resolved"] = True

    def known_gap(self, task):
        return self.data["gaps"].get(task)

    def summary(self):
        mods = {}
        for name, e in self.data["modalities"].items():
            mods[name] = {
                "discovered": e.get("discovered"),
                "budget": e.get("budget"),
                "results": len(e.get("results", [])),
                "errors": len(e.get("errors", [])),
            }
        gaps = self.data.get("gaps", {})
        by_verdict = {}
        for g in gaps.values():
            by_verdict[g["verdict"]] = by_verdict.get(g["verdict"], 0) + 1
        return {"modalities": mods, "gaps": len(gaps),
                "by_verdict": by_verdict}


class Agent:
    """发现→课程→求解→存状态的最小循环"""

    def __init__(self, state_path="realworld_state.json"):
        self.state = State(state_path)
        self.adapters = {}

    def register(self, adapter):
        self.adapters[adapter.name] = adapter
        return adapter

    def run(self, name, cold=False):
        ad = self.adapters[name]
        entry = self.state.entry(name)
        try:
            if cold or not entry.get("discovered"):
                entry["capabilities"] = ad.discover()
                entry["discovered"] = True
                if hasattr(ad, "predict_budget"):
                    entry["budget"] = ad.predict_budget()
            entry["curriculum"] = ad.curriculum()
            res = ad.solve()
            entry["results"].append(res)
            entry.setdefault("errors", [])
            return {"modality": name, "result": res,
                    "budget": entry.get("budget")}
        except BaseException as e:      # 记录而非崩溃
            entry.setdefault("errors", []).append(repr(e))
            return {"modality": name, "error": repr(e)}
        finally:
            self.state.save()

    def route(self, sample):
        """只凭一个观察样本判断用哪个适配器"""
        import numpy as np
        if isinstance(sample, str):
            return "text"
        if isinstance(sample, np.ndarray):
            return "vision" if sample.ndim >= 2 else "audio"
        if isinstance(sample, (tuple, list)) and sample and \
                isinstance(sample[0], (tuple, list)):
            return "grid"
        return None
