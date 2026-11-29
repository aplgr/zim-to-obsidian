from pathlib import Path
from urllib.parse import unquote
import re

import pytest

from zim_to_obsidian.cli import main
from zim_to_obsidian.converter import PageInfo, convert_page_body


def write_page(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Content-Type: text/x-zim-wiki\n\n" + body, encoding="utf-8")


@pytest.mark.parametrize(("source", "expected"), [
    (r"[[.\attachment.pdf]]", "[attachment.pdf](./Plan/attachment.pdf)"),
    (r"{{.\Bild.png?width=320}}", "![[./Plan/Bild.png|320]]"),
    ("{{./Bild [1] #2.png?width=320}}",
     r"![Bild \[1\] #2.png|320](./Plan/Bild%20%5B1%5D%20%232.png)"),
    ("[[./Plan [final] (2) #1.pdf]]",
     r"[Plan \[final\] (2) #1.pdf](./Plan/Plan%20%5Bfinal%5D%20%282%29%20%231.pdf)"),
    ("[[./attachment.pdf|Right ] bracket]]", r"[Right \] bracket](./Plan/attachment.pdf)"),
    ("[[./A]]]", r"[A\]](./Plan/A%5D)"),
    ("[[Foo]][[./attachment.pdf|Beleg]]", "[[Foo]][Beleg](./Plan/attachment.pdf)"),
    ("[[Broken [[Ok]]", "[[Broken [[Ok]]"),
    ("[[https://example.org/?q=a%20b#here|@work]]",
     "[@work](https://example.org/?q=a%20b#here)"),
    ("[[Project @work|Label @work]]", "[[Project @work|Label @work]]"),
    ("![[Plan @work.png|320]] {{./Plan @work.png?width=320}}",
     "![[Plan @work.png|320]] ![[./Plan/Plan @work.png|320]]"),
    ("[Label @work](./x(2).pdf) @work", "[Label @work](./x(2).pdf) #work"),
    ("//See [[Page]] and @work//", "*See [[Page]] and #work*"),
    ("__alice@example.org__", "<u>alice@example.org</u>"),
    ("//alice@example.org//", "*alice@example.org*"),
    ("//__first_last/team+@example.org__// @work",
     "*<u>first_last/team+@example.org</u>* #work"),
    ("__alice@example.org first__last/team+@example.org @work",
     "__alice@example.org first__last/team+@example.org #work"),
    ("__alice@example.org and bob@example.org__",
     "<u>alice@example.org and bob@example.org</u>"),
    ("@work @über_blick @2026 @plan_2026", "#work #über_blick @2026 #plan_2026"),
    ("====== @work ======", "# #work"),
    (r"\@work name+@example.org https://example.org/@handle @work",
     r"\@work name+@example.org https://example.org/@handle #work"),
    ("''@work [[./file.pdf]] __raw__'' @work", "`@work [[./file.pdf]] __raw__` #work"),
    ("''literal ` code''", "``literal ` code``"),
    ("``literal ` @work`` @work", "``literal ` @work`` #work"),
    ("'''\n```\n[[./file.pdf]] @work __raw__\n'''\n@work",
     "````\n```\n[[./file.pdf]] @work __raw__\n````\n#work"),
    ("'''\n@work", "```\n@work\n```"),
    ("```python\n'@work'\n```\n@work", "```python\n'@work'\n```\n#work"),
    ("~~~~\n@work\n~~~~\n@work", "~~~~\n@work\n~~~~\n#work"),
])
def test_inline_and_code(source: str, expected: str, tmp_path: Path) -> None:
    page = PageInfo(tmp_path / "Plan.txt", Path("Plan"), Path("Plan.md"), "Plan", "Plan")
    assert convert_page_body(source, page, {}) == expected + "\n"


def test_cli_copied_files_match_encoded_links(tmp_path: Path) -> None:
    src = tmp_path / "zim"
    out = tmp_path / "vault"
    page = src / "Projekt" / "Plan.txt"
    folder = page.with_suffix("")
    folder.mkdir(parents=True)
    filenames = ("Report [final] (2) #1.pdf", "Has space.pdf", "Both%20names.pdf", "Both names.pdf",
                 "Literal%20name.pdf", "Bad%FFname.pdf")
    for name in filenames:
        (folder / name).write_bytes(name.encode())
    write_page(
        page,
        "[[.\\Report [final] (2) #1.pdf|Bericht]]\n"
        "[[./Has%20space.pdf]]\n"
        "[[./Both%20names.pdf]]\n"
        "[[./Literal%20name.pdf]]\n"
        "[[./Bad%FFname.pdf]]\n"
        "[[Projekt\\Project @work]] @work\n",
    )
    write_page(page.parent / "Project @work.txt", "Linked page")

    assert main([str(src), str(out), "--no-frontmatter"]) == 0
    note = out / "Projekt" / "Plan.md"
    lines = note.read_text(encoding="utf-8").splitlines()
    assert lines[-1] == "[[Projekt/Project @work]] #work"
    assert (note.parent / "Project @work.md").is_file()
    links = [re.search(r"\]\((\./[^)]+)\)$", line) for line in lines[:-1]]
    assert all(links)
    names = [filenames[i] for i in (0, 1, 2, 4, 5)]
    for match, name in zip(links, names):
        assert match is not None
        actual = note.parent / unquote(match[1])
        assert actual.name == name
        assert actual.read_bytes() == name.encode()
