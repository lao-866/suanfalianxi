from parser_core import (
    Trie,
    build_default_parser,
    GreedyScheduler
)

parser = build_default_parser()

# ==============================
# 测试1：检查自己新增的10条指令
# ==============================

test_cases = [
    ("治疗队友", "heal", "队友"),
    ("复活队友", "revive", "队友"),
    ("防御怪物", "defend", "怪物"),
    ("逃离地牢", "escape", "地牢"),
    ("装备长剑", "equip", "长剑"),
    ("卸下盾牌", "unequip", "盾牌"),
    ("释放火球", "cast_spell", "火球"),
    ("购买药水", "buy", "药水"),
    ("出售装备", "sell", "装备"),
    ("观察陷阱", "inspect", "陷阱"),
]

for raw, action, target in test_cases:

    cmd = parser.parse(raw)

    assert cmd.valid is True
    assert cmd.action == action
    assert cmd.target == target

    print(f"测试通过：{raw} -> {cmd.action}")

# ==============================
# 测试2：Trie 插入与自动补全
# ==============================

trie = Trie()

trie.insert("治疗队友")
trie.insert("治疗自己")
trie.insert("治疗宠物")
trie.insert("装备长剑")
trie.insert("装备盾牌")

assert trie.starts_with("治疗") is True
assert trie.starts_with("装备") is True
assert trie.starts_with("飞行") is False

results = trie.autocomplete("治疗")

assert len(results) == 3
assert "治疗队友" in results
assert "治疗自己" in results
assert "治疗宠物" in results

print("Trie 自动补全：", results)

# ==============================
# 测试3：Top-K 数量限制
# ==============================

results = trie.autocomplete("治疗", limit=2)

assert len(results) == 2

print("Top-2 自动补全：", results)

# ==============================
# 测试4：未知指令和自动补全建议
# ==============================

cmd = parser.parse("治")

assert cmd.valid is False
assert "治疗队友" in cmd.suggestions

print("指令补全建议：", cmd.suggestions)

# ==============================
# 测试5：贪心优先级调度
# ==============================

commands = [
    parser.parse("购买药水"),
    parser.parse("治疗队友"),
    parser.parse("释放火球"),
    parser.parse("装备长剑"),
    parser.parse("未知指令")
]

scheduled = GreedyScheduler.schedule(commands)

assert [c.priority for c in scheduled] == [
    10, 8, 7, 3
]

print("\n贪心调度结果：")

for cmd in scheduled:
    print(cmd.raw_text, "优先级：", cmd.priority)

print("\n全部测试通过！")