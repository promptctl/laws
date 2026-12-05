"""Tests for generate.py. Run: python3 -m unittest discover plugins/laws/source"""
from __future__ import annotations

import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

import generate


class SourceTree:
    """A scratch copy of the sources and the committed outputs, safe to edit."""

    def __enter__(self) -> "SourceTree":
        self.dir = Path(tempfile.mkdtemp())
        self.source = self.dir / "code"
        self.plugin_dir = self.dir / "plugin"
        self.target = self.plugin_dir / "skills/code/SKILL.md"
        shutil.copytree(generate.SOURCE, self.source)
        for output_dir in ("skills/code", "agents"):
            shutil.copytree(generate.PLUGIN_DIR / output_dir, self.plugin_dir / output_dir)
        return self

    def args(self) -> list[str]:
        return ["--source", str(self.source), "--plugin-dir", str(self.plugin_dir)]

    def __exit__(self, *exc) -> None:
        shutil.rmtree(self.dir)

    def edit(self, relative: str, old: str, new: str, count: int | None = None) -> None:
        """Replace old, which must occur exactly once - or, given count, at least once, replacing the first count."""
        path = self.source / relative
        text = path.read_text()
        found = text.count(old)
        if found != 1 and not (count and found >= 1):
            raise AssertionError(f"{relative}: expected one {old!r}, found {found}")
        path.write_text(text.replace(old, new, count or 1))

    def check(self) -> tuple[int, str]:
        with redirect_stderr(StringIO()) as err, redirect_stdout(StringIO()):
            code = generate.main(["--check", *self.args()])
        return code, err.getvalue()

    def generate(self) -> tuple[int, str, str]:
        with redirect_stderr(StringIO()) as err, redirect_stdout(StringIO()) as out:
            code = generate.main(self.args())
        return code, out.getvalue(), err.getvalue()


def skill_text() -> str:
    return generate.build().outputs[0].text


class CommittedSkill(unittest.TestCase):
    def test_committed_outputs_are_current(self):
        for output in generate.build().outputs:
            with self.subTest(output=output.path):
                self.assertEqual(
                    (generate.PLUGIN_DIR / output.path).read_text(),
                    output.text,
                    f"{output.path} is stale: run python3 plugins/laws/source/generate.py",
                )

    def test_no_single_line_comment_reaches_the_skill(self):
        # Every directive is a single-line comment; the skill's one real comment spans lines.
        leaked = [l for l in skill_text().splitlines()
                  if l.strip().startswith("<!--") and l.strip().endswith("-->")]
        self.assertEqual(leaked, [])

    def test_generated_notice_closes_the_frontmatter(self):
        lines = skill_text().splitlines(keepends=True)
        self.assertEqual(lines[0], "---\n")
        self.assertEqual(lines[lines.index("---\n", 1) - 1], generate.NOTICE)

    def test_index_lists_every_included_law_in_skeleton_order(self):
        skeleton = (generate.SOURCE / "skeleton.md").read_text()
        included = re.findall(r"^<!-- include: laws/(.+)\.md -->$", skeleton, re.M)
        text = skill_text()
        index = text.split("Laws (cited in code as `[LAW:<token>]`):\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(re.findall(r"`([^`]+)`", index), included)
        self.assertTrue(all(len(l) <= generate.INDEX_WIDTH for l in index.splitlines()))

    def test_run_reports_what_it_built(self):
        with SourceTree() as tree:
            code, out, _ = tree.generate()
        self.assertEqual(code, 0)
        self.assertRegex(out, r"wrote nothing in .*: 24 laws, 2 framings\n$")


class Agent(unittest.TestCase):
    def test_agent_is_the_skill_body_under_its_own_frontmatter(self):
        out = {o.path: o.text for o in generate.build().outputs}
        (skill_head, skill_body), (agent_head, agent_body) = (
            out[path].split("\n---\n", 1) for path in ("skills/code/SKILL.md", "agents/code.md"))
        self.assertEqual(agent_body, skill_body)
        self.assertIn("cacheTtl: 1h", agent_head)
        self.assertNotIn("cacheTtl", skill_head)

        def description(head: str) -> str:
            found = [l for l in head.splitlines() if l.startswith("description: ")]
            self.assertEqual(len(found), 1, f"one description line in {head!r}")
            return found[0]
        self.assertNotEqual(description(agent_head), description(skill_head))

class StalenessCheck(unittest.TestCase):
    def test_unedited_sources_pass(self):
        with SourceTree() as tree:
            self.assertEqual(tree.check(), (0, ""))

    def test_edited_source_without_regenerating_fails(self):
        with SourceTree() as tree:
            tree.edit("laws/one-way-deps.md", "water flows downhill", "water flows uphill")
            code, err = tree.check()
            self.assertEqual(code, 1)
            self.assertIn("SKILL.md is stale", err)

    def test_new_law_enters_the_index(self):
        with SourceTree() as tree:
            (tree.source / "laws" / "zz-new.md").write_text(
                "## [LAW:zz-new] - new\n\n**Stated.**\n\nDiagnostic: *x?*\n"
            )
            tree.edit("skeleton.md", "<!-- include: laws/escape-local-minima.md -->\n",
                      "<!-- include: laws/escape-local-minima.md -->\n\n<!-- include: laws/zz-new.md -->\n")
            self.assertIn("`escape-local-minima` · `zz-new`", generate.build(tree.source).outputs[0].text)

    def test_edited_source_is_written_and_reported(self):
        with SourceTree() as tree:
            tree.edit("laws/one-way-deps.md", "water flows downhill", "water flows uphill")
            code, out, err = tree.generate()
            self.assertIn("water flows uphill", tree.target.read_text())
            self.assertIn("water flows uphill", (tree.plugin_dir / "agents/code.md").read_text())
        self.assertIn("wrote skills/code/SKILL.md, agents/code.md in", out)
        self.assertEqual((code, err), (0, ""))


class Refusals(unittest.TestCase):
    def assertRefused(self, tree: SourceTree, *fragments: str) -> None:
        with self.assertRaises(generate.SourceError) as caught:
            generate.build(tree.source)
        for fragment in fragments:
            self.assertIn(fragment, str(caught.exception))

    def test_law_without_diagnostic_is_named(self):
        with SourceTree() as tree:
            tree.edit("laws/one-way-deps.md", "\nDiagnostic:", "\nAsk:")
            self.assertRefused(tree, "'one-way-deps'", "Diagnostic")

    def test_diagnostic_joined_onto_the_paragraph_before_is_refused(self):
        with SourceTree() as tree:
            tree.edit("laws/one-way-deps.md", "\n\nDiagnostic:", "\nDiagnostic:")
            self.assertRefused(tree, "'one-way-deps'", "Diagnostic")

    def test_law_without_bold_statement_is_named(self):
        with SourceTree() as tree:
            tree.edit("laws/single-enforcer.md", "**Any cross-cutting", "Any cross-cutting")
            self.assertRefused(tree, "'single-enforcer'", "statement")

    def test_unknown_directive_is_refused(self):
        for unknown in ("<!-- law-index:x -->", "<!-- rung: S -->"):
            with self.subTest(unknown=unknown), SourceTree() as tree:
                tree.edit("laws/one-way-deps.md", "\n\nDiagnostic:", f"\n\n{unknown}\n\nDiagnostic:")
                self.assertRefused(tree, "unknown directive")

    def test_directive_with_stray_whitespace_is_refused(self):
        for stray in ("<!-- law-index --> ", "  <!-- law-index -->"):
            with self.subTest(stray=stray), SourceTree() as tree:
                tree.edit("preamble.md", "<!-- law-index -->", stray)
                self.assertRefused(tree, "unknown directive")

    def test_nested_law_file_is_refused(self):
        with SourceTree() as tree:
            (tree.source / "laws" / "sub").mkdir()
            (tree.source / "laws" / "one-way-deps.md").rename(tree.source / "laws" / "sub" / "one-way-deps.md")
            tree.edit("skeleton.md", "laws/one-way-deps.md", "laws/sub/one-way-deps.md")
            self.assertRefused(tree, "is nested")

    def test_nested_law_file_left_out_is_refused(self):
        with SourceTree() as tree:
            (tree.source / "laws" / "sub").mkdir()
            (tree.source / "laws" / "sub" / "x.md").write_text("## [LAW:x] - x\n")
            self.assertRefused(tree, "laws/sub/x.md")

    def test_file_name_must_match_heading(self):
        with SourceTree() as tree:
            tree.edit("laws/one-way-deps.md", "[LAW:one-way-deps]", "[LAW:one-way-dependencies]")
            self.assertRefused(tree, "one-way-dependencies")

    def test_malformed_heading_is_refused(self):
        for heading in ("## [LAW:one-way-deps2] - ", "## [LAW:one-way-deps] — ", "\n## [LAW:one-way-deps] - "):
            with self.subTest(heading=heading), SourceTree() as tree:
                tree.edit("laws/one-way-deps.md", "## [LAW:one-way-deps] - ", heading)
                self.assertRefused(tree, "laws/one-way-deps.md:1")

    def test_law_left_out_of_the_skeleton_is_refused(self):
        with SourceTree() as tree:
            tree.edit("skeleton.md", "<!-- include: laws/one-way-deps.md -->\n", "")
            self.assertRefused(tree, "one-way-deps")

    def test_include_of_a_missing_file_is_refused(self):
        with SourceTree() as tree:
            tree.edit("skeleton.md", "<!-- include: laws/one-way-deps.md -->", "<!-- include: laws/nope.md -->")
            self.assertRefused(tree, "skeleton.md:", "'laws/nope.md' does not exist")

    def test_include_inside_a_law_names_its_own_line(self):
        with SourceTree() as tree:
            path = tree.source / "laws" / "one-way-deps.md"
            lines = path.read_text().splitlines(keepends=True)
            at = next(i for i, line in enumerate(lines) if line.startswith("Diagnostic:")) + 1
            path.write_text("".join(lines[:at] + ["<!-- include: x.md -->\n"] + lines[at:]))
            self.assertRefused(tree, f"laws/one-way-deps.md:{at + 1}: includes do not nest")

    def test_a_head_with_a_directive_is_refused(self):
        with SourceTree() as tree:
            tree.edit("agent-head.md", "name: code\n", "name: code\n<!-- law-index -->\n")
            self.assertRefused(tree, "agent-head.md:3", "no directives")

    def test_a_head_that_does_not_close_is_refused(self):
        with SourceTree() as tree:
            tree.edit("agent-head.md", "1h\n---\n", "1h\n")
            self.assertRefused(tree, "agent-head.md", "opening and closing with ---")

    def test_a_missing_head_is_refused(self):
        with SourceTree() as tree:
            (tree.source / "skill-head.md").unlink()
            self.assertRefused(tree, "skill-head.md", "does not exist")

    def test_a_head_without_a_final_newline_builds_the_same(self):
        with SourceTree() as tree:
            before = tree.target.read_text()
            path = tree.source / "skill-head.md"
            path.write_text(path.read_text().rstrip("\n"))
            self.assertEqual(generate.build(tree.source).outputs[0].text, before)

    def test_include_without_a_file_is_refused(self):
        with SourceTree() as tree:
            tree.edit("skeleton.md", "<!-- include: recap.md -->", "<!-- include -->")
            self.assertRefused(tree, "include names no file")


if __name__ == "__main__":
    unittest.main()
