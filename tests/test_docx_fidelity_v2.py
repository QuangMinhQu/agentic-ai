from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docx_fidelity_v2"))

from bind_content_v2 import apply_review, bind, review_index
from common import json_envelope, stable_hash, xml_signature
from compile_officecli_plan import binding_contract_issues
from execute_officecli_plan import batch_summary
from extract_content_blocks import extract
from extract_profile_v2 import body_elements, field_regions
from extract_self_content import escape, plain_of, recipe_score, render
from qualify_template_v2 import fingerprint, inline_signature
from verify_fidelity_v2 import (bookmark_names, compare_cell, compare_measured_cell,
                                compare_paragraph, compare_preserved, compare_run_formats,
                                equivalent, package_readback, verify_fields)


class StableContentTests(unittest.TestCase):
    def test_ids_are_deterministic_and_content_based(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / "first.md"
            second = Path(folder) / "second.md"
            first.write_text("# Title\n\nAlpha.\n\nBeta.\n", encoding="utf-8")
            second.write_text("# Inserted\n\n# Title\n\nAlpha.\n\nBeta.\n", encoding="utf-8")
            one = extract(first)
            again = extract(first)
            shifted = extract(second)
            self.assertEqual([x["id"] for x in one["blocks"]], [x["id"] for x in again["blocks"]])
            self.assertEqual([x["id"] for x in one["blocks"]], [x["id"] for x in shifted["blocks"]][1:])

    def test_duplicate_blocks_have_unique_stable_occurrences(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "same.md"
            path.write_text("Same.\n\nSame.\n", encoding="utf-8")
            ids = [item["id"] for item in extract(path)["blocks"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(ids[0].endswith("-01"))
            self.assertTrue(ids[1].endswith("-02"))


class BindingTests(unittest.TestCase):
    def test_caption_and_reference_are_explicitly_distinct(self) -> None:
        blocks = {
            "content": {"sha256": "content"},
            "blocks": [
                {"id": "b1", "kind": "Para", "plainText": "[Hình 1. X]", "sourceOrder": 1,
                 "headingLevel": None, "sectionPath": [], "ast": {"t": "Para", "c": []}},
                {"id": "h", "kind": "Header", "plainText": "References", "sourceOrder": 2,
                 "headingLevel": 1, "sectionPath": [], "ast": {"t": "Header", "c": [1, ["", [], []], []]}},
                {"id": "b2", "kind": "Para", "plainText": "[1] Source", "sourceOrder": 3,
                 "headingLevel": None, "sectionPath": [{"level": 1, "text": "References"}],
                 "ast": {"t": "Para", "c": []}}
            ]
        }
        profile = {"template": {"sha256": "template"}, "recipes": {"cap": {}, "ref": {}, "head": {}},
                   "roles": {"caption": {"recipe": "cap"}, "reference": {"recipe": "ref"},
                             "heading-1": {"recipe": "head"}}}
        role_map = {"roles": [
            {"id": "caption", "style": "x", "match": {"block": "Para", "pattern": "^%[Hình"}},
            {"id": "reference", "style": "y", "match": {"block": "Para", "section": "^References"}}
        ]}
        result = bind(blocks, profile, role_map, True)
        mapping = {item["blockId"]: item.get("role") for item in result["bindings"]}
        self.assertEqual(mapping["b1"], "caption")
        self.assertEqual(mapping["b2"], "reference")

    def test_reference_cannot_use_caption_recipe(self) -> None:
        profile = {"recipes": {"caption": {}, "reference": {}},
                   "roles": {"caption": {"recipe": "caption"},
                             "reference": {"recipe": "reference"}}}
        blocks = {"blocks": [{"id": "ref-1"}]}
        binding = {"bindings": [{"blockId": "ref-1", "state": "bound", "verified": True,
                                  "verification": "reviewed",
                                  "role": "reference", "recipe": "caption"}], "issues": []}
        issues = binding_contract_issues(profile, blocks, binding)
        self.assertEqual(issues[0]["type"], "semantic-recipe-mismatch")

    def test_role_cannot_fall_back_to_body_recipe(self) -> None:
        profile = {"recipes": {"body": {}, "caption": {}},
                   "roles": {"body": {"recipe": "body"},
                             "caption": {"recipe": "caption"}}}
        blocks = {"blocks": [{"id": "caption-1"}]}
        binding = {"bindings": [{"blockId": "caption-1", "state": "bound", "verified": True,
                                  "verification": "reviewed",
                                  "role": "caption", "recipe": "body"}], "issues": []}
        issues = binding_contract_issues(profile, blocks, binding)
        self.assertEqual(issues[0]["type"], "semantic-recipe-mismatch")

    def test_required_unclaimed_role_blocks_compilation(self) -> None:
        profile = {"recipes": {"body": {}}, "roles": {"body": {"recipe": "body"}}}
        blocks = {"blocks": [{"id": "body-1"}]}
        binding = {"bindings": [{"blockId": "body-1", "state": "bound", "verified": True,
                                  "verification": "reviewed",
                                  "role": "body", "recipe": "body"}],
                   "issues": [{"type": "required-role-unclaimed", "role": "abstract"}]}
        issues = binding_contract_issues(profile, blocks, binding)
        self.assertEqual(issues[0]["type"], "binding-artifact-issue")

    def test_blanket_confirmation_is_not_a_review(self) -> None:
        profile = {"recipes": {"body": {}}, "roles": {"body": {"recipe": "body"}}}
        blocks = {"blocks": [{"id": "body-1"}]}
        binding = {"bindings": [{"blockId": "body-1", "state": "bound", "verified": True,
                                  "verification": "blanket-confirmed",
                                  "role": "body", "recipe": "body"}], "issues": []}
        issues = binding_contract_issues(profile, blocks, binding)
        self.assertEqual(issues[0]["type"], "blanket-confirmed-binding")

    def test_claim_count_without_semantic_confirmation_is_rejected(self) -> None:
        profile = {"recipes": {"reference": {}},
                   "roles": {"reference": {"recipe": "reference"}}}
        blocks = {"blocks": [{"id": "claim-1"}]}
        binding = {"bindings": [{"blockId": "claim-1", "state": "bound", "verified": False,
                                  "role": "reference", "recipe": "reference"}], "issues": []}
        issues = binding_contract_issues(profile, blocks, binding)
        self.assertEqual(issues[0]["type"], "unverified-binding")


class FidelityFaultInjectionTests(unittest.TestCase):
    def expected_paragraph(self) -> dict:
        return {
            "blockId": "b", "path": "/body/p[1]",
            "baseStyle": {"id": "Normal", "name": "Normal"},
            "paragraph": {"style": "Normal", "outlineLvl": "1", "align": "both"},
            "effective": {"effective.size": "13pt", "effective.font.ascii": "Times New Roman",
                          "effective.font.hAnsi": "Times New Roman"},
            "runs": [{"type": "run", "text": "Text", "format": {}}]
        }

    def actual_paragraph(self) -> dict:
        return {"style": "Normal", "text": "Text",
                "format": {"outlineLvl": "1", "align": "justify"},
                "children": [{"type": "run", "text": "Text",
                              "format": {"size": "13pt", "font.latin": "Times New Roman"},
                              "children": []}]}

    def failed_names(self, expected: dict, actual: dict) -> set[str]:
        gates: list[dict] = []
        compare_paragraph(gates, expected, actual)
        return {item["name"] for item in gates if item["status"] != "PASS"}

    def test_body_12pt_vs_13pt_is_rejected(self) -> None:
        actual = self.actual_paragraph()
        actual["children"][0]["format"]["size"] = "12pt"
        self.assertIn("b /body/p[1] effective.size", self.failed_names(self.expected_paragraph(), actual))

    def test_body_14pt_vs_13pt_is_rejected(self) -> None:
        actual = self.actual_paragraph()
        actual["children"][0]["format"]["size"] = "14pt"
        self.assertIn("b /body/p[1] effective.size", self.failed_names(self.expected_paragraph(), actual))

    def test_font_slot_change_is_rejected(self) -> None:
        actual = self.actual_paragraph()
        actual["children"][0]["format"]["font.latin"] = "Arial"
        failed = self.failed_names(self.expected_paragraph(), actual)
        self.assertIn("b /body/p[1] effective.font.ascii", failed)
        self.assertIn("b /body/p[1] effective.font.hAnsi", failed)

    def test_heading_without_outline_is_rejected(self) -> None:
        actual = self.actual_paragraph()
        actual["format"].pop("outlineLvl")
        self.assertIn("b /body/p[1] paragraph.outlineLvl",
                      self.failed_names(self.expected_paragraph(), actual))

    def test_wrong_base_style_is_rejected(self) -> None:
        actual = self.actual_paragraph()
        actual["style"] = "Caption"
        self.assertIn("b /body/p[1] base style", self.failed_names(self.expected_paragraph(), actual))

    def test_caption_using_body_style_is_rejected(self) -> None:
        expected = self.expected_paragraph()
        expected["baseStyle"] = {"id": "Caption", "name": "Caption"}
        self.assertIn("b /body/p[1] base style",
                      self.failed_names(expected, self.actual_paragraph()))

    def test_correct_named_style_with_wrong_effective_size_is_rejected(self) -> None:
        expected = self.expected_paragraph()
        expected["baseStyle"] = {"id": "Caption", "name": "Caption"}
        actual = self.actual_paragraph()
        actual["style"] = "Caption"
        actual["children"][0]["format"]["size"] = "12pt"
        self.assertIn("b /body/p[1] effective.size", self.failed_names(expected, actual))

    def test_justify_and_ooxml_both_are_same_canonical_alignment(self) -> None:
        self.assertTrue(equivalent("justify", "both", "align"))

    def test_table_cell_12pt_vs_13pt_is_rejected(self) -> None:
        expected = {"row": 1, "column": 1, "text": "Header", "recipe": {
            "baseStyle": {"id": "Normal", "name": "Normal"}, "paragraphDirect": {},
            "effective": {"effective.size": "13pt", "effective.font.ascii": "Times New Roman"}}}
        actual = {"text": "Header", "children": [{"type": "paragraph", "style": "Normal",
                  "format": {"size": "12pt", "font.latin": "Times New Roman"}}]}
        gates: list[dict] = []
        compare_cell(gates, "table", expected, actual)
        self.assertTrue(any(item["status"] == "REJECT" and item["name"].endswith("effective.size")
                            for item in gates))


class RuntimeProtocolTests(unittest.TestCase):
    def test_batch_warning_can_still_be_atomically_complete(self) -> None:
        value = {"results": [{"success": True}],
                 "summary": {"total": 1, "succeeded": 1, "failed": 0, "skipped": 0},
                 "warnings": [{"code": "warning"}]}
        self.assertEqual(batch_summary(value)["failed"], 0)

    def test_output_file_spill_is_read(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            spill = Path(folder) / "spill.json"
            spill.write_text(json.dumps({"summary": {"failed": 0}}), encoding="utf-8")
            proc = subprocess.CompletedProcess([], 0, stdout=json.dumps(
                {"success": True, "data": {"outputFile": str(spill)}}), stderr="")
            self.assertEqual(json_envelope(proc)["summary"]["failed"], 0)

    def test_plan_fingerprint_is_order_independent(self) -> None:
        self.assertEqual(stable_hash({"b": 2, "a": 1}), stable_hash({"a": 1, "b": 2}))

    def test_package_readback_detects_blank_body_and_multiple_sections(self) -> None:
        document = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:pPr><w:sectPr/></w:pPr></w:p>
    <w:sectPr/>
  </w:body>
</w:document>
"""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "blank-two-section.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", document)
            package = package_readback(path)
        self.assertFalse(package["hasBodyText"])
        self.assertEqual(package["sectionCount"], 2)


class BindingReviewTests(unittest.TestCase):
    """Verification is a statement about one block, never a bulk flag."""

    def binding(self) -> dict:
        return {"blockId": "b-1", "state": "bound", "role": "caption",
                "recipe": "style:TplCaption", "verified": False}

    def test_unreviewed_block_is_not_verified_and_is_reported(self) -> None:
        issues: list[dict] = []
        result = apply_review(self.binding(), {}, False, issues)
        self.assertFalse(result["verified"])
        self.assertEqual(result["verification"], "candidate-only")
        self.assertEqual([item["type"] for item in issues], ["unreviewed-binding"])

    def test_blanket_confirmation_is_recorded_as_blanket(self) -> None:
        result = apply_review(self.binding(), {}, True, [])
        self.assertTrue(result["verified"])
        self.assertEqual(result["verification"], "blanket-confirmed")

    def test_review_can_move_a_block_to_the_role_it_really_has(self) -> None:
        decisions = {"b-1": {"blockId": "b-1", "role": "reference",
                             "recipe": "style:TplReference", "decision": "approved",
                             "basis": "entry opens with a bracketed number"}}
        result = apply_review(self.binding(), decisions, False, [])
        self.assertEqual((result["role"], result["recipe"], result["verification"]),
                         ("reference", "style:TplReference", "reviewed"))
        self.assertTrue(result["verified"])

    def test_rejected_block_becomes_unsupported_not_silently_bound(self) -> None:
        decisions = {"b-1": {"blockId": "b-1", "decision": "rejected", "basis": "no role fits"}}
        result = apply_review(self.binding(), decisions, True, [])
        self.assertEqual(result["state"], "unsupported")
        self.assertFalse(result["verified"])

    def test_a_block_cannot_be_decided_twice(self) -> None:
        with self.assertRaises(Exception):
            review_index({"decisions": [{"blockId": "b-1", "decision": "approved"},
                                        {"blockId": "b-1", "decision": "rejected"}]})


class EquationScopeTests(unittest.TestCase):
    """Strict mode copies typography; it does not invent an equation face."""

    def test_equation_without_a_template_exemplar_is_refused(self) -> None:
        from compile_officecli_plan import Builder, emit_block
        profile = {"recipes": {"body": {"id": "body", "baseStyle": {"id": "Normal"},
                                        "write": {"paragraph": {}, "run": {}}}},
                   "roles": {"body": {"recipe": "body"}}, "inventory": {"equations": 0}}
        block = {"id": "b-1", "kind": "Para",
                 "ast": {"t": "Para", "c": [{"t": "Math", "c": [{"t": "DisplayMath"}, "x^2"]}]}}
        binding = {"blockId": "b-1", "state": "bound", "recipe": "body", "role": "body"}
        issues: list[dict] = []
        builder = Builder(0, 0, Path("."))
        emit_block(builder, block, binding, profile, issues)
        self.assertEqual([item["type"] for item in issues], ["unsupported-equation"])
        self.assertEqual(builder.operations, [])


class TemplateInventoryTests(unittest.TestCase):
    """A field spanning several paragraphs cannot be rebuilt paragraph by paragraph."""

    NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

    def body(self, inner: str):
        import xml.etree.ElementTree as ET
        return ET.fromstring(f"<w:body {self.NS}>{inner}</w:body>")

    def test_multi_paragraph_field_becomes_one_preserved_region(self) -> None:
        body = self.body(
            '<w:p><w:r><w:t>before</w:t></w:r></w:p>'
            '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText> TOC \\o "1-3" </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t>entry one</w:t></w:r></w:p>'
            '<w:p><w:r><w:instrText> PAGEREF _Toc1 \\h </w:instrText></w:r>'
            '<w:r><w:t>3</w:t></w:r></w:p>'
            '<w:p><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
            '<w:p><w:r><w:t>after</w:t></w:r></w:p>')
        regions = field_regions(body_elements(body))
        self.assertEqual(len(regions), 1)
        self.assertEqual((regions[0]["startOrdinal"], regions[0]["endOrdinal"]), (2, 4))
        self.assertEqual(regions[0]["bookmarkTargets"], ["_Toc1"])

    def test_field_inside_one_paragraph_is_not_a_region(self) -> None:
        body = self.body(
            '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText> PAGE </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t>1</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
        self.assertEqual(field_regions(body_elements(body)), [])

    def test_body_records_carry_bookmarks_pictures_and_emptiness(self) -> None:
        body = self.body(
            '<w:p><w:bookmarkStart w:name="_Toc1" w:id="1"/><w:r><w:t>Heading</w:t></w:r></w:p>'
            '<w:p/>'
            '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>cell</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')
        records = body_elements(body)
        self.assertEqual([item["kind"] for item in records], ["paragraph", "paragraph", "table"])
        self.assertEqual(records[0]["bookmarks"], ["_Toc1"])
        self.assertFalse(records[0]["empty"])
        self.assertTrue(records[1]["empty"])
        self.assertEqual(records[2]["path"], "/body/tbl[1]")


class PreservedRegionFaultTests(unittest.TestCase):
    """A replayed region is only preserved if an independent reader still finds it."""

    def test_corrupted_preserved_text_is_rejected(self) -> None:
        gates: list[dict] = []
        expected = {"kind": "preserved", "blockId": "preserved-16-41#1",
                    "path": "/body/p[16]", "sourceOrdinal": 16, "text": "Tóm tắt\t3"}
        compare_preserved(gates, expected,
                          {"children": [{"type": "run", "text": "Tóm tắt\t9"}]})
        self.assertEqual([item["status"] for item in gates], ["REJECT"])

    def test_intact_preserved_text_passes(self) -> None:
        gates: list[dict] = []
        expected = {"kind": "preserved", "blockId": "p#1", "path": "/body/p[16]",
                    "sourceOrdinal": 16, "text": "Tóm tắt\t3"}
        compare_preserved(gates, expected,
                          {"children": [{"type": "run", "text": "Tóm tắt\t3"}]})
        self.assertEqual([item["status"] for item in gates], ["PASS"])

    def test_a_lost_bookmark_target_is_visible(self) -> None:
        paragraphs = [{"children": [{"type": "bookmark", "format": {"name": "_Toc1"}},
                                    {"type": "run", "text": "Heading"}]}]
        self.assertEqual(bookmark_names(paragraphs), {"_Toc1"})
        self.assertEqual(bookmark_names([{"children": []}]), set())


class RawFallbackFaultTests(unittest.TestCase):
    """A recorded raw operation without a readback test is a silent edit."""

    W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

    def test_the_same_fragment_under_a_different_prefix_matches(self) -> None:
        as_w = f'<w:rPr {self.W}><w:rStyle w:val="Hyperlink"/><w:sz w:val="26"/></w:rPr>'
        as_ns0 = ('<ns0:rPr xmlns:ns0="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                  '<ns0:rStyle ns0:val="Hyperlink" /><ns0:sz ns0:val="26" /></ns0:rPr>')
        self.assertEqual(xml_signature(as_w), xml_signature(as_ns0))

    def test_a_changed_value_does_not_match(self) -> None:
        original = f'<w:rPr {self.W}><w:rStyle w:val="Hyperlink"/></w:rPr>'
        tampered = f'<w:rPr {self.W}><w:rStyle w:val="Emphasis"/></w:rPr>'
        self.assertNotEqual(xml_signature(original), xml_signature(tampered))

    def test_a_dropped_child_does_not_match(self) -> None:
        original = f'<w:rPr {self.W}><w:rStyle w:val="Hyperlink"/><w:sz w:val="26"/></w:rPr>'
        tampered = f'<w:rPr {self.W}><w:rStyle w:val="Hyperlink"/></w:rPr>'
        self.assertNotEqual(xml_signature(original), xml_signature(tampered))


class BreakKindFaultTests(unittest.TestCase):
    """A page break is not a line break: swapping them moves every later page."""

    def gates_for(self, want: list[str], have: list[str]) -> list[dict]:
        gates: list[dict] = []
        expected = {"blockId": "structural:/body/p[43]", "path": "/body/p[43]",
                    "baseStyle": {"id": "Heading1", "name": "heading 1"},
                    "paragraph": {}, "effective": {}, "runs": [], "breaks": want}
        actual = {"style": "heading 1", "format": {},
                  "children": [{"type": "break", "format": {"breakType": kind}}
                               for kind in have]}
        compare_paragraph(gates, expected, actual)
        return [item for item in gates if item["name"].endswith(" breaks")]

    def test_page_break_rebuilt_as_line_break_is_rejected(self) -> None:
        self.assertEqual([item["status"] for item in self.gates_for(["page"], ["textWrapping"])],
                         ["REJECT"])

    def test_matching_break_kind_passes(self) -> None:
        self.assertEqual([item["status"] for item in self.gates_for(["page"], ["page"])], ["PASS"])


class MeasuredCellFaultTests(unittest.TestCase):
    """A column-majority recipe cannot express one highlighted row; the per-cell gate can."""

    def gates_for(self, have: dict) -> list[dict]:
        gates: list[dict] = []
        expected = {"row": 3, "column": 1, "text": "XGB",
                    "measured": {"color": "#FF0000", "padding.left": 100,
                                 "border.top": "single;8;000000"}}
        compare_measured_cell(gates, "b-1", expected, {"text": "XGB", "format": have})
        return gates

    def test_lost_cell_colour_is_rejected(self) -> None:
        statuses = [item["status"] for item in
                    self.gates_for({"padding.left": 100, "border.top": "single",
                                    "border.top.sz": 8, "border.top.color": "#000000"})]
        self.assertIn("REJECT", statuses)

    def test_lost_cell_padding_is_rejected(self) -> None:
        statuses = [item["status"] for item in
                    self.gates_for({"color": "#FF0000", "border.top": "single",
                                    "border.top.sz": 8, "border.top.color": "#000000"})]
        self.assertIn("REJECT", statuses)

    def test_matching_cell_passes(self) -> None:
        statuses = [item["status"] for item in
                    self.gates_for({"color": "#FF0000", "padding.left": 100,
                                    "border.top": "single", "border.top.sz": 8,
                                    "border.top.color": "#000000"})]
        self.assertEqual(set(statuses), {"PASS"})


class RunFormattingGateTests(unittest.TestCase):
    """The gate that a visual review had to find first: run formatting was never compared."""

    def gates_for(self, want: dict, have: dict) -> list[dict]:
        gates: list[dict] = []
        compare_run_formats(gates, "b-1", [{"type": "run", "text": "TITLE", "format": want}],
                            [{"type": "run", "text": "TITLE", "format": have}])
        return gates

    def test_dropped_caps_is_rejected(self) -> None:
        gates = self.gates_for({"caps": "true"}, {})
        self.assertEqual([item["status"] for item in gates], ["REJECT"])

    def test_matching_run_formatting_passes(self) -> None:
        gates = self.gates_for({"caps": "true"}, {"caps": True})
        self.assertEqual([item["status"] for item in gates], ["PASS"])

    def test_a_property_dropped_on_part_of_a_line_is_rejected(self) -> None:
        gates: list[dict] = []
        compare_run_formats(gates, "b-1",
                            [{"type": "run", "text": "bold", "format": {"bold": "true"}},
                             {"type": "run", "text": "plain", "format": {}}],
                            [{"type": "run", "text": "boldplain", "format": {}}])
        self.assertIn("REJECT", [item["status"] for item in gates])


class QualificationScopeTests(unittest.TestCase):
    """Run splitting is a serialization detail; dropping a property is not."""

    def paragraph(self, runs: list[dict]) -> dict:
        return {"type": "paragraph", "path": "/body/p[1]", "format": {"align": "justify"},
                "children": runs}

    def test_merged_runs_match_split_runs(self) -> None:
        split = self.paragraph([{"type": "run", "text": "Tri tue ", "format": {"bold": True}},
                                {"type": "run", "text": "nhan tao", "format": {"bold": True}}])
        merged = self.paragraph([{"type": "run", "text": "Tri tue nhan tao",
                                  "format": {"bold": True}}])
        self.assertEqual(fingerprint(split), fingerprint(merged))

    def test_a_property_lost_on_one_run_does_not_match(self) -> None:
        good = self.paragraph([{"type": "run", "text": "abcd", "format": {"caps": True}}])
        bad = self.paragraph([{"type": "run", "text": "ab", "format": {"caps": True}},
                              {"type": "run", "text": "cd", "format": {}}])
        self.assertNotEqual(fingerprint(good), fingerprint(bad))

    def test_where_a_bookmark_closes_is_not_compared_but_its_name_is(self) -> None:
        with_end = inline_signature([{"type": "bookmark", "format": {"name": "_Toc1"}},
                                     {"type": "run", "text": "x", "format": {}},
                                     {"type": "bookmarkEnd", "format": {"name": "_Toc9"}}])
        without = inline_signature([{"type": "bookmark", "format": {"name": "_Toc1"}},
                                    {"type": "run", "text": "x", "format": {}}])
        self.assertEqual(with_end, without)
        self.assertEqual(with_end["marks"], [{"type": "bookmark", "name": "_Toc1"}])


class SelfContentTests(unittest.TestCase):
    """The template's own content must survive the Markdown round trip unchanged."""

    def test_punctuation_survives_pandoc(self) -> None:
        samples = ["[1] Nguyen, A. (2024). *Not emphasis* — see http://x.y?a=b&c=d",
                   "Hình 1. Sơ đồ 100% <tag> _under_ #hash |pipe| ~tilde~ ^caret^"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "escaped.md"
            path.write_text("\n\n".join(escape(item) for item in samples) + "\n",
                            encoding="utf-8")
            blocks = extract(path)["blocks"]
        self.assertEqual([item["plainText"] for item in blocks], samples)

    def test_adjacent_runs_with_one_format_become_one_emphasis_span(self) -> None:
        items = [{"type": "text", "text": "Tri tue ", "bold": True, "italic": False, "link": None},
                 {"type": "text", "text": "nhan tao", "bold": True, "italic": False, "link": None}]
        self.assertEqual(render(items, "media/"), "**Tri tue nhan tao**")

    def test_emphasis_marks_stay_off_the_surrounding_spaces(self) -> None:
        items = [{"type": "text", "text": " word ", "bold": False, "italic": True, "link": None}]
        self.assertEqual(render(items, "media/"), "*word*")

    def test_plain_text_matches_what_pandoc_will_read_back(self) -> None:
        items = [{"type": "text", "text": "Hinh 2. ", "bold": False, "italic": False, "link": None},
                 {"type": "picture", "asset": {"alt": "sơ đồ", "file": "image2.png"}}]
        self.assertEqual(plain_of(items), "Hinh 2. sơ đồ")

    def test_recipe_is_penalised_for_formatting_it_would_not_write(self) -> None:
        recipe = {"write": {"paragraph": {"align": "justify"}, "run": {}},
                  "baseStyle": {"id": "Normal", "name": "Normal"}}
        plain = {"style": "Normal", "format": {"align": "justify"}}
        italic = {"style": "Normal", "format": {"align": "justify", "italic": True}}
        self.assertGreater(recipe_score(plain, recipe)["score"],
                           recipe_score(italic, recipe)["score"])


if __name__ == "__main__":
    unittest.main()
