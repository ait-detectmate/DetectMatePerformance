from detectmateperformance.lib.bind_class import Templates
from detectmateperformance._iparser import clean_strings
from detectmateperformance import drain

import polars as pl


class TestCommonMethods:

    def test_cluster_logs_df(self):
        df = pl.DataFrame({"Content": ["hello world, 12 1cia2o1", "Ciao! ? bella bella"]})

        expected = {'3_Ciao_bella': ['Ciao bella bella'], '4_hello_world': ['hello world VAR VAR']}
        assert drain.cluster_logs_df(clean_strings(df), depth=2) == expected

        expected = {
            '3_Ciao_bella_bella': ['Ciao bella bella'], '4_hello_world_VAR': ['hello world VAR VAR']
        }
        assert drain.cluster_logs_df(clean_strings(df), depth=3) == expected

    def test_cluster_logs_df_special_cases(self):
        df = pl.DataFrame({"Content": ["hello world, 12 ciao", "Ciao bella bella"]})

        expected = {'2_Ciao': ['Ciao bella bella'], '2_hello': ['hello world VAR ciao']}
        assert drain.cluster_logs_df(clean_strings(df), depth=1, max_child=2) == expected

        expected = {
            '3_Ciao_bella_bella_None_None_None_None_None_None_None': ['Ciao bella bella'],
            '4_hello_world_VAR_ciao_None_None_None_None_None_None': ['hello world VAR ciao']
        }
        assert drain.cluster_logs_df(clean_strings(df), depth=10) == expected

    def test_bind_method(self):
        assert isinstance(drain.drain_generator(
            [["hello there", "ciaooo bellaa ciaoo"], ["general kenobi"]], 0.4
        ), Templates)


class TestDrain:
    def test_add_reset(self):
        drain_ = drain.Drain()
        assert len(drain_) == 0

        drain_.add("Hello world")
        drain_.add("Hello world")
        drain_.add("Hello planet")
        assert len(drain_) == 3

        drain_.reset()
        assert len(drain_) == 0

    def test_drain(self):
        drain_ = drain.Drain(depth=1, sim=0.3)
        assert len(drain_) == 0

        drain_.add("hello tobias my man")
        drain_.add("hello guillermo my man")
        drain_.add("hello julie my woman")

        tree_match = drain_.generate()
        template = tree_match.match_log("hello tobias my man").get_all_templates()[0]
        assert "hello VAR my VAR" == template

    def test_drain_preserves_input_order(self) -> None:
        logs = [
            "job run aaaabbbb",
            "client connected",
            "job run aaaaaaaa",
            "job run aaaabbbb",
            "job run bbbbbbbb",
        ]

        tree_match = drain.Drain()(logs)

        assert tree_match.get_templates(do_print=False) == [
            "job run <*>",
            "client connected",
        ]
        matched_logs = tree_match.match_batch(logs)
        assert matched_logs.get_all_events_ids() == [0, 1, 0, 0, 0]

    def test_drain_keeps_templates_after_an_empty_log(self) -> None:
        drain_ = drain.Drain()
        drain_.add("")
        drain_.add("hello there general kenobi")
        drain_.add("hello there captain kenobi")

        tree_match = drain_.generate()

        assert tree_match.get_templates(do_print=False) == ["", "hello there <*> kenobi"]
        result = tree_match.match_log("hello there sargent kenobi")[0]
        assert result["EventID"] == 1
        assert result["Template"] == "hello there <*> kenobi"

    def test_num_cases(self):
        drain_ = drain.Drain(depth=1)
        drain_.add("Hello 1ad231b1")
        drain_.add("Hello 2a2sss1")

        tree_match = drain_.generate()
        template = tree_match.match_log("Hello world").get_all_templates()[0]
        assert "Hello VAR" == template

    def test_drain_pipeline(self):
        drain_ = drain.Drain(sim=0.3, max_child=1000, depth=2)
        regex = r"type=(?P<Type>\w+) msg=audit\((?P<Time>[^:]+):(?P<Serial>\d+)\): (?P<Content>.*)"

        templates = drain_(logs="tests/test_data/audit.log", regex=regex).get_templates(False)
        assert len(templates) == 10
