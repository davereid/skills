# PHP reviews

Load this for any PHP codebase (see step 1). It adds PHP checks to "Simpler or existing code" and "Conventions" in step 8, on top of any framework reference such as `references/drupal.md`.

## Style nits

Raise these as nits: they don't change behavior.

- `array_merge()` for a fixed number of arrays, where unpacking (`[...$a, ...$b]`) reads better and behaves the same on PHP 8.1 and later: lists are appended, and later string keys replace earlier ones. `array_merge(...$listOfArrays)` for a variable number of arrays is fine. In Drupal, `NestedArray::mergeDeep()` is the choice when nested arrays should be merged rather than replaced.
- Method names that repeat their class's name, such as `IntervalSelect::getIntervalOptions()` where `getOptions()` says the same, since callers write the class or object first. A word that names something else, as in `Menu::getMenuLinkForEntity()`, is fine, and so is a repeated word the name needs to make sense on its own, as in `RedirectHelper::findRedirect()` rather than `find()`. Only raise it for unreleased methods: renaming a released one breaks callers.

## Tests

- Test doubles made with `createMock()` that the test never sets expectations on (`expects()`), only return values (`method()->willReturn()`): suggest `createStub()`. PHPUnit 12.5 reports each mock without expectations as a notice ("No expectations were configured for the mock object"), which fails CI jobs on newer PHPUnit, such as Drupal's next-major job, while PHPUnit 11 doesn't report it. `createStub()` works on both.

These are conventions many PHP projects share. Where the project's own code or docs do it differently, the project wins (see "Conventions" in step 8).
