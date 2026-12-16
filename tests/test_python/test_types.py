from detectmateperformance.match_tree import TreeMatcher
from detectmateperformance.types_ import LogTemplates, ParsedLogs, Parsed, Templates


path_temp = "tests/test_data/audit_templates.txt"

msg = ["Hello, world!", "Goodbye, world! goodbye"]

templates = [
    "Hello <*>, world=<*>:<*> <*>", "Goodbye <*>, world=<*>:<*> <*>"
]


class TestCaseTemplates:
    def test_len(self):
        log_temp = LogTemplates(templates)
        assert len(log_temp) == 2

    def test_shape(self):
        log_temp = LogTemplates(templates)
        assert log_temp.shape() == (2, 4)

    def test_templates(self):
        log_temp = LogTemplates(templates)

        assert log_temp.get_next() == ["Hello", "VAR", "world", "VAR"]
        assert log_temp.get_next() == ["Goodbye", "VAR", "world", "VAR"]
        assert log_temp.get_next() == []

    def test_from_file(self):
        log_temp = LogTemplates.from_file(path_temp)
        assert log_temp.shape() == (9, 50)

    def test_eq(self):
        assert LogTemplates(msg) == LogTemplates(msg)
        assert LogTemplates(msg) != LogTemplates(["hi"])

    def test_eq_after_an_empty_template(self):
        entries = ["Hello <*>", "", "Goodbye <*>"]
        assert LogTemplates(entries) == LogTemplates(entries)
        assert LogTemplates(entries) != LogTemplates(["Hello <*>", "", "Ciao <*>"])
        assert TreeMatcher(LogTemplates(entries)).templates == LogTemplates(entries)
        assert LogTemplates(Templates(["Hello VAR", "", "Goodbye VAR"])) == LogTemplates(entries)


class TestCaseParsed:
    def test_len(self):
        parsed = ParsedLogs(LogTemplates.from_file(path_temp), 5)
        assert len(parsed) == 5

    def test_add_elements(self):
        parsed = ParsedLogs(LogTemplates(templates), 5)
        assert parsed.shape() == (5, 0)

        parsed[0] = "Hello VAR world VAR"
        parsed[3] = "ciaoo bellaaa"

        assert parsed[0]["Template"] == "Hello <*> world <*>"
        assert parsed[3]["Template"] == "template not found"

    def test_get_all_ids(self):
        parsed = ParsedLogs(LogTemplates(templates), 3)
        parsed[0] = "Hello VAR world VAR"
        parsed[1] = "ciaoo bellaaa"
        parsed[2] = "Hello VAR world VAR"

        expected = [0, -1, 0]
        assert parsed.get_all_events_ids() == expected

    def test_get_all_templates(self):
        parsed = ParsedLogs(LogTemplates(templates), 2)
        parsed[0] = "Hello VAR world VAR"
        parsed[1] = "ciaoo bellaaa"

        expected = ["Hello VAR world VAR", "template not found"]
        assert parsed.get_all_templates() == expected

    def test_add_elements_with_vars(self):
        parsed = ParsedLogs(LogTemplates(templates), 5, with_vars=True)
        assert parsed.shape() == (5, 0)
        parsed[0] = ("Hello VAR world VAR", "")
        parsed[3] = ("ciaoo bellaaa", "a b c")

        assert parsed[0]["Template"] == "Hello <*> world <*>"
        assert parsed[0]["ParamList"] == []
        assert parsed[3]["Template"] == "template not found"
        assert parsed[3]["ParamList"] == ["a", "b", "c"]

    def test_get_all_variables(self):
        parsed = ParsedLogs(LogTemplates(templates), 2, with_vars=True)
        parsed[0] = ("Hello VAR world VAR", "")
        parsed[1] = ("ciaoo bellaaa", "a b c")

        expected = ["", "a b c"]
        assert parsed.get_all_vars() == expected

    def test_add_elements_shape_(self):
        parsed = ParsedLogs(LogTemplates(templates), 5)
        assert parsed.shape() == (5, 0)

    def test_init_from_class(self) -> None:
        temp = LogTemplates.from_file(path_temp)
        parsed = Parsed(temp.inst, 2)

        assert len(ParsedLogs.from_cls(parsed)) == 2
