"""مشروع تنقيب البيانات: ماذا يشتري الناس معًا؟
تصميم وبرمجة: خلود علي
خوارزمية Apriori على 9,835 فاتورة حقيقية (Groceries dataset)"""
import csv
import json
import os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))


def read(path):
    with open(path, encoding="utf-8") as f:
        return [frozenset(x.strip() for x in row if x.strip()) for row in csv.reader(f) if row]


def apriori(baskets, support):
    """نبدأ بمنتج واحد، ثم نوسع المتكرر فقط: إذا كان المنتج نادرًا فكل مجموعة فيها هذا المنتج نادرة"""
    total, found = len(baskets), {}
    groups = {frozenset([item]) for b in baskets for item in b}
    while groups:
        count = dict.fromkeys(groups, 0)
        size = len(next(iter(groups)))
        for b in baskets:
            for g in (map(frozenset, combinations(b, size)) if size < 3 else groups):
                if g in count and g <= b:
                    count[g] += 1
        good = {g: c / total for g, c in count.items() if c / total >= support}
        found.update(good)
        groups = {a | b for a in good for b in good if len(a | b) == size + 1
                  and all(frozenset(s) in good for s in combinations(a | b, size))}
    return found


def rules(found, confidence):
    out = []
    for group, support in found.items():
        for n in range(1, len(group)):
            for left in map(frozenset, combinations(group, n)):
                conf = support / found[left]
                if conf >= confidence:
                    right = group - left
                    out.append({"if": sorted(left), "then": sorted(right), "support": round(support, 4),
                                "confidence": round(conf, 3), "lift": round(conf / found[right], 2)})
    return sorted(out, key=lambda r: (-r["lift"], r["if"], r["then"]))


if __name__ == "__main__":
    baskets = read(os.path.join(HERE, "groceries.csv"))
    found = apriori(baskets, .01)
    result = rules(found, .1)
    items = sorted(((next(iter(g)), round(s, 4)) for g, s in found.items() if len(g) == 1), key=lambda x: -x[1])
    with open(os.path.join(HERE, "rules.js"), "w", encoding="utf-8") as f:
        f.write("const DATA=" + json.dumps({"total": len(baskets), "items": items, "rules": result}, ensure_ascii=False))
    print(f"الفواتير: {len(baskets)}، المنتجات المتكررة: {len(items)}، القواعد: {len(result)}\n")
    for r in result[:8]:
        print(f"{' + '.join(r['if'])} -> {' + '.join(r['then'])}  | confidence {r['confidence']:.0%} | lift {r['lift']}")
