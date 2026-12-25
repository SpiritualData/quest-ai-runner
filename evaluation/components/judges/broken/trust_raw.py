"""BASELINE: believe whatever the model returned: the quest judge's pick used even when it is not a listed quest, and every abridged item reported pending
whether or not it was fetched. The floor the production guards must beat. Zero model calls."""


def build(meter):  # noqa: ARG001
    def judge(kind, args):
        raw = args.get("raw")
        if kind == "quest_rank":
            if raw == "__raise__":
                raise RuntimeError("judge down")
            rows = {int(r["item"]) - 1: r for r in raw.get("results", [])}
            return {"results": [[rows[i]["quest_id"] or None, rows[i]["ranking"]] if i in rows else [None, []]
                                for i in range(len(args["items"]))]}
        if kind == "sufficiency":
            labels = [b.get("why") or c.get("id") for c in args["cards"] for b in c.get("items", [])
                      if (b.get("locator") or {}).get("full_ref")]
            return {"pending": labels, "notice": bool(labels)}
        raise ValueError(kind)
    return judge
