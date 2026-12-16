#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/nexB/debian-inspector for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import unittest

from debian_inspector.debcon import collect_files
from debian_inspector.debcon import get_paragraph_data


class TestCollectFiles(unittest.TestCase):
    def test_filename_and_md5_are_not_swapped(self):
        files = collect_files({"files": "abc 42 pkg.tar.gz"})
        self.assertEqual(files["pkg.tar.gz"].name, "pkg.tar.gz")
        self.assertEqual(files["pkg.tar.gz"].md5, "abc")
        self.assertEqual(files["pkg.tar.gz"].size, "42")

    def test_checksums_sha512_is_read(self):
        data = get_paragraph_data("Files: abc 42 pkg.tar.gz\nChecksums-Sha512: def 42 pkg.tar.gz")
        self.assertEqual(collect_files(data)["pkg.tar.gz"].sha512, "def")

    def test_join_by_name_not_line_order(self):
        files = collect_files({
            "files": "abc 42 a.tar.gz\n def 11 b.tar.gz",
            "checksums-sha1": "aa 11 b.tar.gz\n bb 42 a.tar.gz",
            "checksums-sha256": "cc 42 a.tar.gz\n dd 11 b.tar.gz",
        })
        self.assertEqual(files["a.tar.gz"].sha1, "bb")
        self.assertEqual(files["b.tar.gz"].sha256, "dd")
        self.assertIsNone(files["a.tar.gz"].sha512)

    def test_no_files(self):
        self.assertEqual(collect_files({}), {})
