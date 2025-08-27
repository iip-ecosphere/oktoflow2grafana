#!/usr/bin/python3

import unittest
import unittest.mock as mock

from regap_app.main import main, parse_args


class TestMain(unittest.TestCase):
    def test_main(self):
        with (
            mock.patch("regap_app.main.uvicorn.run") as patched_uvicorn_run,
            mock.patch("regap_app.main.parse_args") as patched_parse_args,
        ):
            patched_parse_args.return_value = parse_args([])

            with self.assertRaises(SystemExit):
                main()
            patched_uvicorn_run.assert_called_once()


class TestArgumentParser(unittest.TestCase):
    def test_no_args(self):
        cmd_args = parse_args([])

        self.assertFalse(cmd_args.show_version)


if __name__ == "__main__":
    unittest.main()
