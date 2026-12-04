"""HeroDungeon M5 玩家指令解析核心模块"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Command:
    raw_text: str
    action: str
    target: str = ""
    priority: int = 1
    valid: bool = True
    suggestions: List[str] = field(default_factory=list)


class TrieNode:
    def __init__(self):
        self.children: Dict[str, "TrieNode"] = {}
        self.is_end: bool = False
        self.word: Optional[str] = None


class Trie:
    """Trie 前缀树"""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        word = word.strip()

        if not word:
            return

        node = self.root

        for ch in word.lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()

            node = node.children[ch]

        node.is_end = True
        node.word = word

    def _find_node(self, prefix: str) -> Optional[TrieNode]:
        node = self.root

        for ch in prefix.strip().lower():
            if ch not in node.children:
                return None

            node = node.children[ch]

        return node

    def starts_with(self, prefix: str) -> bool:
        return self._find_node(prefix) is not None

    def autocomplete(
        self, prefix: str, limit: int = 5
    ) -> List[str]:

        if limit <= 0:
            return []

        start_node = self._find_node(prefix)

        if start_node is None:
            return []

        results: List[str] = []

        def dfs(curr: TrieNode):
            if len(results) >= limit:
                return

            if curr.is_end and curr.word is not None:
                results.append(curr.word)

            for ch in sorted(curr.children.keys()):
                dfs(curr.children[ch])

                if len(results) >= limit:
                    return

        dfs(start_node)

        return results


class CommandRegistry:
    """哈希表指令注册表"""

    def __init__(self):
        self._table: Dict[str, Tuple[str, int]] = {}

    def register(
        self,
        keyword: str,
        action: str,
        priority: int = 1
    ) -> None:

        keyword = keyword.strip().lower()

        if not keyword:
            return

        self._table[keyword] = (action, priority)

    def lookup(
        self, keyword: str
    ) -> Optional[Tuple[str, int]]:

        return self._table.get(keyword.strip().lower())

    @property
    def keywords(self) -> List[str]:
        return list(self._table.keys())


class CommandParser:
    """统一指令解析器，支持中英文混合输入"""

    PUNCT = "，。！？,.!?;；"

    def __init__(
        self,
        registry: CommandRegistry,
        trie: Trie
    ):
        self.registry = registry
        self.trie = trie

    def normalize(self, text: str) -> str:
        cleaned = text.strip()

        for ch in self.PUNCT:
            cleaned = cleaned.replace(ch, " ")

        return " ".join(cleaned.split())

    def parse(self, raw_text: str) -> Command:
        norm = self.normalize(raw_text)

        # 1. 检查空字符串和纯标点
        if not norm:
            print("提示：指令不能为空，请重新输入！")

            return Command(
                raw_text=raw_text,
                action="invalid",
                valid=False
            )

        # 2. 英文指令及带空格的中英文指令
        parts = norm.split(" ", 1)
        hit = self.registry.lookup(parts[0])

        if hit:
            action, prio = hit
            target = parts[1] if len(parts) > 1 else ""

            return Command(
                raw_text=raw_text,
                action=action,
                target=target,
                priority=prio,
                valid=True
            )

        # 3. 中文无空格指令，最长前缀匹配
        keywords = sorted(
            self.registry.keywords,
            key=len,
            reverse=True
        )

        for keyword in keywords:

            if keyword.isascii():
                continue

            if norm.lower().startswith(keyword):
                hit = self.registry.lookup(keyword)

                if hit:
                    action, prio = hit

                    target = norm[len(keyword):].strip()

                    return Command(
                        raw_text=raw_text,
                        action=action,
                        target=target,
                        priority=prio,
                        valid=True
                    )

        # 4. 未知指令，进行 Trie 自动补全
        suggestions = self.trie.autocomplete(
            norm, limit=5
        )

        if not suggestions:
            suggestions = self.trie.autocomplete(
                norm[:2], limit=5
            )

        # 5. 友好错误提示
        print(f"提示：无法识别指令“{raw_text}”！")

        if suggestions:
            print("你是不是想输入以下指令：")

            for suggestion in suggestions:
                print(f"  - {suggestion}")

        else:
            print("未找到相关指令，请检查输入。")
            print("例如：打开宝箱、open chest、攻击史莱姆")

        return Command(
            raw_text=raw_text,
            action="unknown",
            valid=False,
            suggestions=suggestions
        )


class GreedyScheduler:
    """贪心多指令调度器"""

    @staticmethod
    def schedule(commands: List[Command]) -> List[Command]:

        valid_cmds = [
            c for c in commands if c.valid
        ]

        return sorted(
            valid_cmds,
            key=lambda c: c.priority,
            reverse=True
        )


def build_default_parser() -> CommandParser:

    reg = CommandRegistry()

    templates = [
        # 原有指令
        ("使用", "use_item", 10),
        ("use", "use_item", 10),
        ("喝下", "use_item", 10),
        ("捡起", "pickup", 7),
        ("pickup", "pickup", 7),
        ("打开", "open", 6),
        ("open", "open", 6),
        ("攻击", "attack", 5),
        ("attack", "attack", 5),
        ("移动", "move", 3),
        ("go", "move", 3),

        # 自己新增的10条指令
        ("治疗", "heal", 10),
        ("复活", "revive", 9),
        ("防御", "defend", 8),
        ("逃离", "escape", 9),
        ("装备", "equip", 7),
        ("卸下", "unequip", 4),
        ("释放", "cast_spell", 8),
        ("购买", "buy", 3),
        ("出售", "sell", 3),
        ("观察", "inspect", 5),
    ]

    for kw, act, prio in templates:
        reg.register(kw, act, prio)

    trie = Trie()

    vocab = [
        # 原有词汇
        "打开宝箱",
        "打开木门",
        "打开铁门",
        "打击怪物",
        "使用红色药水",
        "使用蓝色药水",
        "使用铜钥匙",
        "攻击史莱姆",
        "攻击骷髅兵",
        "捡起金币",
        "捡起钥匙",
        "use red potion",
        "use blue potion",
        "use key",
        "open chest",
        "open door",
        "attack slime",
        "go north",

        # 自己新增的10条指令模板
        "治疗队友",
        "复活队友",
        "防御怪物",
        "逃离地牢",
        "装备长剑",
        "卸下盾牌",
        "释放火球",
        "购买药水",
        "出售装备",
        "观察陷阱",
    ]

    for w in vocab:
        trie.insert(w)

    return CommandParser(reg, trie)

if __name__ == "__main__":

    parser = build_default_parser()

    print("====== HeroDungeon 地牢指令系统 ======")
    print("支持中英文指令，输入 exit 退出游戏")

    while True:

        raw = input("\n请输入玩家指令：")

        if raw.strip().lower() == "exit":
            print("已退出地牢指令系统！")
            break

        cmd = parser.parse(raw)

        if cmd.valid:
            print("解析成功！")
            print("动作：", cmd.action)
            print("目标：", cmd.target)
            print("优先级：", cmd.priority)