import unittest
import HtmlTestRunner

suite = unittest.defaultTestLoader.discover('.', pattern='test_unicode_tools.py')

runner = HtmlTestRunner.HTMLTestRunner(
    output='.',
    report_name='test_unicode_tools_documentation'
)

runner.run(suite)