# The reset test, shown failing without the value write-back (S-010 action 2a; PM5-01, AA-54, PM6-01)

`tests_extra/test_export_runtime.py::test_reset_test_fails_when_the_write_back_is_removed` builds `tests_extra/cpp/pd_dsp_tests.cpp`
against the exported Blues Breaker engine with `-DPD_TESTING -DPD_TEST_NO_WRITEBACK` (which leaves `applyHostValuesAtOnce()`
out of `PdDsp::reset`) and requires the `reset` mode to exit 1 with `FAIL` on standard error. It passed on both runners at
4a246ee13f4b191d039acd02735856b11d50c0f9 (CI run for that commit, test_export_runtime `extra-passed` lists), next to
`test_reset_writes_the_current_host_values`, which passes on the same code with the write-back in place. CI writes the transcript of
the failing run to `artifacts/reset-writeback-removed.txt`; that artifact needs a login to download, so the transcript below was made
locally, against the one-pot stand-in engine used for compile checks (not the exported engine), with the same driver:

```
$ g++ -std=c++17 -O1 -DPD_TESTING -DPD_TEST_NO_WRITEBACK -I standin/src tests_extra/cpp/pd_dsp_tests.cpp standin/src/Engine.cpp -o nowriteback
$ ./nowriteback reset ; echo "exit $?"
FAIL: reset at the same rate: pot 0 is not at the host value
exit 1
```
