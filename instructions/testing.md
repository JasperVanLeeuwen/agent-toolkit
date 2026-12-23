## Testing

- **Write a failing test first.** For anything that can be tested, write the test, run it and
  watch it fail for the reason you expect, then write the code that makes it pass.
- **Test behaviour, not implementation.** A test says what the code must do, so it survives a
  refactor and fails when the behaviour breaks.
- **Keep tests reliable.** Tests do not depend on each other, on their order, on the time of day
  or on the network, unless that is what they test. A flaky test is a bug to fix, not to retry.
- **Show the test output.** Run the full test suite before you say work is done and include its
  result in your report. A test you did not run is not evidence.
