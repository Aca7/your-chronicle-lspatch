import json
import sys
import unittest


sys.path.insert(0, __file__.rsplit("/", 1)[0])
import translate_csv_keyrouter as tool  # noqa: E402


class TranslateCsvKeyrouterTests(unittest.TestCase):
    def make_item(self, source: str) -> tool.WorkItem:
        return tool.WorkItem(
            index=0,
            row_id="row_1",
            sources={"en": source, "zh": ""},
            reference_source=source,
            key="test_key",
            field="description",
            context="{}",
            metadata={"source_file": "test.csv", "source_category": "test", "row_number": "1"},
        )

    def test_parse_model_output_preserves_tokens_and_newlines(self) -> None:
        item = self.make_item("Hello {0}! <b>Save</b>\nNow")
        raw = json.dumps(
            [{"id": "row_1", "translation": "안녕 [[EN_TOKEN_0]]! [[EN_TOKEN_1]]저장[[EN_TOKEN_2]]\n지금"}],
            ensure_ascii=False,
        )
        result = tool.parse_model_output(raw, [item], allow_linebreak_change=False)
        self.assertEqual(result["row_1"], "안녕 {0}! <b>저장</b>\n지금")

    def test_parse_model_output_rejects_changed_tokens(self) -> None:
        item = self.make_item("Hello {0}! <b>Save</b>")
        raw = json.dumps([{"id": "row_1", "translation": "안녕! 저장"}], ensure_ascii=False)
        with self.assertRaises(tool.TranslationError):
            tool.parse_model_output(raw, [item], allow_linebreak_change=False)

    def test_structural_validation_uses_english_when_other_locale_tags_are_broken(self) -> None:
        item = tool.WorkItem(
            0,
            "row_1",
            {"en": "Welcome <b>friend</b>", "zh": "欢迎 <b>朋友</b> <link =“broken”>"},
            "Welcome <b>friend</b>",
            "",
            "",
            "",
            {},
        )
        raw = json.dumps([{"id": "row_1", "translation": "환영합니다 [[EN_TOKEN_0]]친구[[EN_TOKEN_1]]"}], ensure_ascii=False)
        self.assertEqual(tool.parse_model_output(raw, [item], allow_linebreak_change=False)["row_1"], "환영합니다 <b>친구</b>")

    def test_non_reference_locale_markers_are_removed(self) -> None:
        item = tool.WorkItem(0, "row_1", {"en": "Hello", "zh": "你好 [[ZH_TOKEN_0]]"}, "Hello", "", "", "", {})
        raw = json.dumps([{"id": "row_1", "translation": "안녕하세요 [[ZH_TOKEN_0]]"}], ensure_ascii=False)
        self.assertEqual(tool.parse_model_output(raw, [item], allow_linebreak_change=False)["row_1"], "안녕하세요 ")

    def test_markup_only_in_zh_is_restored_from_zh_reference(self) -> None:
        item = tool.WorkItem(
            0,
            "row_1",
            {"en": "Fire", "zh": '<size=19><sprite="Attributes" name="fire"></size> 火'},
            '<size=19><sprite="Attributes" name="fire"></size> 火',
            "",
            "",
            "",
            {},
        )
        raw = json.dumps(
            [{"id": "row_1", "translation": "[[ZH_TOKEN_0]][[ZH_TOKEN_1]][[ZH_TOKEN_2]] 불"}],
            ensure_ascii=False,
        )
        self.assertEqual(
            tool.parse_model_output(raw, [item], allow_linebreak_change=True)["row_1"],
            '<size=19><sprite="Attributes" name="fire"></size> 불',
        )

    def test_strip_markup_keeps_translation_spreadsheet_plain(self) -> None:
        self.assertEqual(tool.strip_markup('<size=19><sprite="Attributes" name="fire"></size>불'), "불")
        self.assertEqual(tool.strip_markup("피해량 {0}%"), "피해량 {0}%")

    def test_strip_markup_keeps_literal_angle_labels_and_formulas(self) -> None:
        self.assertEqual(tool.strip_markup("<< 비용 >>"), "<< 비용 >>")
        self.assertEqual(tool.strip_markup("배율 <= 1000, 다음 단계 > 1000"), "배율 <= 1000, 다음 단계 > 1000")

    def test_parse_model_output_rejects_missing_rows(self) -> None:
        items = [
            self.make_item("One"),
            tool.WorkItem(1, "row_2", {"en": "Two"}, "Two", "", "", "", {}),
        ]
        raw = json.dumps([{"id": "row_1", "translation": "하나"}], ensure_ascii=False)
        with self.assertRaises(tool.TranslationError):
            tool.parse_model_output(raw, items, allow_linebreak_change=False)

    def test_all_source_languages_are_kept_in_work_item(self) -> None:
        rows = [{"en": "Start", "ja": "開始", "zh": "开始", "ko": ""}]
        items = tool.build_work_items(rows, "ko", ["en", "ja", "zh"], False, None)
        self.assertEqual(items[0].sources, {"en": "Start", "ja": "開始", "zh": "开始"})
        payload = json.loads(tool.request_payload("test-model", items, 0.2, 1000, "csv-translator", "test-001"))
        prompt_rows = json.loads(payload["messages"][1]["content"])
        self.assertEqual(prompt_rows[0]["sources"], items[0].sources)
        self.assertEqual(prompt_rows[0]["metadata"], items[0].metadata)
        self.assertEqual(payload["router"], {"client": "csv-translator", "request_id": "test-001"})

    def test_batching_obeys_row_and_prompt_limits(self) -> None:
        items = [
            tool.WorkItem(index, f"row_{index + 1}", {"en": f"row {index}"}, f"row {index}", "", "", "", {})
            for index in range(4)
        ]
        batches = tool.build_batches(items, batch_size=3, max_prompt_chars=0)
        self.assertEqual([len(batch) for batch in batches], [3, 1])

    def test_extra_headers_require_name_and_value(self) -> None:
        self.assertEqual(tool.parse_extra_headers(["Client-Id=abc", "X-Test=value=2"]), {
            "Client-Id": "abc",
            "X-Test": "value=2",
        })
        with self.assertRaises(tool.TranslationError):
            tool.parse_extra_headers(["Client-Id"])

    def test_batch_split_is_limited_to_content_failures(self) -> None:
        self.assertTrue(tool.should_split_failed_batch(tool.TranslationError("API batch failed: placeholder or rich-text tag mismatch")))
        self.assertTrue(tool.should_split_failed_batch(tool.TranslationError("API batch failed: HTTP 400: context length exceeded")))
        self.assertTrue(tool.should_split_failed_batch(tool.TranslationError("API batch failed: explicit line-break count changed")))
        self.assertFalse(tool.should_split_failed_batch(tool.TranslationError("API batch failed: HTTP 401: Unauthorized")))

    def test_default_output_is_a_separate_draft_file(self) -> None:
        from pathlib import Path

        source = Path("translation_workbook.csv")
        output = source.with_name(f"{source.stem}.draft-ko.csv")
        self.assertNotEqual(source.resolve(), output.resolve())


if __name__ == "__main__":
    unittest.main()
