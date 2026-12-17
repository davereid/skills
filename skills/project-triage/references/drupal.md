# Drupal reviews

Load this for any Drupal site or extension, whatever the host (see step 1). It adds Drupal checks to "Simpler or existing code" and "Conventions" in step 8. Search core and contrib as installed in the user's checkout (`web/core`, `web/modules/contrib`; a module set up with ddev-drupal-contrib has them too) to confirm each point before raising it, and cite the core file that does it the right way.

## Static analysis

Read the PR's CI results for phpstan (with phpstan-drupal and the deprecation rules), phpcs (`Drupal` and `DrupalPractice`), ESLint with core's config, and CSpell. drupal.org GitLab CI runs all of them; other projects may not. When CI doesn't, run phpstan and phpcs in the review checkout with the project's own config. Don't repeat in comments what CI already reports.

## Core already does it

Look for code that does by hand what core provides:

- **Services:** `arguments` or tags in `*.services.yml` that `_defaults: { autowire: true, autoconfigure: true }` would supply. Find which interfaces core tags automatically in the installed version, rather than from memory: `grep -rn -A1 "registerForAutoconfiguration" web/core --include="*.php"` (core's `CoreServiceProvider` and core modules' service providers). A tag listed there is redundant in `*.services.yml`; any other tag still has to be written out. A `parent` on an autowired service replaces autowiring, so constructor arguments added later aren't passed.
- **Logging:** an injected logger channel in a service, where `LoggerAwareInterface` and `LoggerAwareTrait` would get `logger.channel.<module>` from core. Hook classes are the exception: core doesn't autoconfigure them, so they inject the channel. Loggers typed as `LoggerChannelInterface` where PSR-3's `LoggerInterface` would do: only code that calls a channel method such as `setLoggers()` needs the narrower type.
- **Hooks:** procedural hooks in `.module` files, where the core version the project supports has `#[Hook]` classes. Modules that also support core before 11.1 keep `#[LegacyHook]` procedural shims that call the hook class, and register the hook classes in `*.services.yml`, since older cores don't; once the minimum core is 11.1, both should go.
- **Cacheability:** API methods whose result depends on config, entities or other cacheable data, with no way for callers to get its cache tags and contexts. A trailing optional `?CacheableMetadata $cacheability = NULL`, as core's `EntityListBuilder::getOperations()` and `hook_entity_operation()` take, that the method adds to, and passes on to the hooks it invokes, lets callers add it to their render arrays.
- **Access:** a module's own access machinery, such as methods returning `AccessResult`, a `$cacheability` parameter to carry their cache metadata, or an alter hook so other modules can change the decision. For a decision about an entity, an operation in its access control handler (`checkAccess()`) does all of that: results carry cacheability, are cached per entity and account, and `hook_ENTITY_TYPE_access()` already lets other modules forbid or allow it, so the module's own hooks and alters can go. For a route, an access check service (`AccessInterface`, tagged `access_check`) does.
- **Optional integrations:** hooks for another module mixed into the main hook class, or settings for it stored in the module's own config, where core's patterns would keep them apart and clean up on uninstall: a hook class for that module (`src/Hook/<Module>Hooks.php`) with `#[HookDependsOnModule('<module>')]` (Drupal 11.5 and later; for older cores, `#[Hook('<hook>', module: '<module>')]` on each implementation (11.1 and later), or `moduleExists()` checks with a `@todo` to switch for hooks that allow only one implementation per module), and third-party settings on the module's config entities, added with a form alter and an `#entity_builders` callback, as `MenuUiHooks` does for content types.
- **Plugin cacheability:** plugins with their own methods for cache tags, contexts or max-age, where implementing `CacheableDependencyInterface` lets callers add the plugin with `addCacheableDependency()`.
- **Settings forms:** a `ConfigFormBase` that reads defaults and saves values by hand in `buildForm()` and `submitForm()`, where `#config_target` (core 10.2 and later) maps each field to its config key and reports config validation errors on that field.
- **Config validation:** custom validation for config values, where core's config schema constraints exist (`grep -rn "<constraint>" web/core --include="*.schema.yml"`), e.g. `ExtensionName` and `ExtensionAvailable` for extension names, as in `core.extension`.
- **Config schema:** settings a change saves in config (plugin defaults, settings form keys, theme settings) with no schema, or a schema whose types don't match the saved values, such as a `boolean` for a checkbox exported as `1`. A plugin that extends another can reuse its parent's schema type rather than copying the mapping. Check with core's `SchemaCheckTrait` (`checkConfigSchema()`) over the exported config.
- **Caching:** hand-rolled static caches, where a memory cache bin (`cache.memory`, typed as `CacheBackendInterface`) and `__METHOD__`-based cache IDs would do; caches of data from config entities that may be unsaved, without the entity type's list cache tag.
- **Utilities:** hand-written escaping, encoding, URL, HTML or array helpers, or PHP functions called with hand-picked flags, where core's utility classes already do it: `Drupal\Component\Utility` (`Html`, `UrlHelper`, `Xss`, `NestedArray`, `Unicode`, `Crypt`), `Drupal\Component\Serialization` (`Json`, `Yaml`) and `Drupal\Core\Utility`. For example, `json_encode()` with `JSON_HEX_*` flags for inline JavaScript is what `Json::encode()` does.
- **JavaScript:** `DOMContentLoaded`, top-level code or jQuery where `Drupal.behaviors` with `once()` belongs; markup built inline instead of `Drupal.theme` functions; untranslated strings instead of `Drupal.t()`; custom announcements or debouncing instead of `Drupal.announce()` and `Drupal.debounce()`.
- **CSS:** physical properties (`margin-left`) where logical ones (`margin-inline-start`) support right-to-left languages; hard-coded colors in admin CSS that only suit one theme's light mode, where Default Admin's variables with a fallback (`var(--admin-color-bg-warning, #fdf8ed)`, with `light-dark()` in the fallback for dark mode) work in every admin theme.
- **Tests:** a custom test logger instead of Symfony's `BufferingLogger`; external URLs where the test site's own pages would do; recipe tests that don't use `RecipeRunner`; a functional test where a kernel test would do.

## Patterns core avoids

- Entity storage stored in a property (phpstan-drupal's `drupal.entityStoragePropertyAssignment`): inject the entity type manager and call `getStorage()` where it's used.
- Plugins, forms and controllers that override the constructor to inject services, instead of setting them in `create()`; `readonly` properties a subclass's `create()` can't set.
- Overrides of a parent's method (`defaultConfiguration()`, `buildConfigurationForm()`, `getCacheTags()`) that don't call `parent::`, without a comment saying why.
- Non-static callbacks stored in a form (`#element_validate`, `#validate`, `#entity_builders`); render callbacks (`#pre_render`, `#lazy_builder`) without `#[TrustedCallback]`.
- An inline `@var` or an early-return `if` to narrow a type the context guarantees, such as `$form_state->getFormObject()` in an entity form's `hook_form_FORM_ID_alter()`, instead of `assert($x instanceof …)` on its own line: phpstan understands the assert, and a wrong assumption fails in development instead of being silently skipped. An `if` is right for types that can legitimately differ.
- `\Drupal::service()` or `\Drupal::currentUser()` in classes that can take injected services. Static methods, such as static utility classes and static form callbacks, are the exception.
- `$container->has() ? $container->get() : NULL` instead of `ContainerInterface::NULL_ON_INVALID_REFERENCE`.
- Update hooks that load or save entities, or call services that invoke hooks; `hook_deploy_NAME()` in a contributed module (it only runs through Drush).
- Deprecated core APIs, or APIs missing from the lowest core version `core_version_requirement` allows: read that version's code, not the installed core.
- A lower-level API used to avoid a core version split, when core added an API for the job in a version newer than the lowest one the module supports: suggest calling the new API and the old one through `DeprecationHelper::backwardsCompatibleCall()` (`currentVersion: \Drupal::VERSION`, `deprecatedVersion: '<version that added it>'`). The lower-level API can behave differently: an options provider given a made-up entity, instead of `OptionsAllowedValuesInterface::getAllowedValues()` (core 11.5) or `options_allowed_values()` before it, passes that entity to an `allowed_values_function` that expects `NULL` when there's no entity.
- PHP functions or syntax newer than the lowest PHP version the lowest supported core requires.
- Drush command classes in a Composer package of type `drupal-drush` that aren't in `<namespace>\Drush\Commands` or whose names don't end in `DrushCommands`: Drush 12 doesn't discover them, though Drush 13 does. New commands extending `Drush\Commands\DrushCommands`, which Drush 14 deprecates and Drush 15 removes.
- Drush commands that support Drush 14 and report results with `$this->logger()->success()`, which fails there (`The log level "success" does not exist`): Drush 12 and 13's own commands use the logger, and Drush 14 and 15's use `$this->io()->success()`, so ask for a check of `Drush::getMajorVersion()`, or `io()->success()` when only Drush 14 and later are supported. Routine events logged to Drupal's log at notice level or above from a command, which Drush prints next to the command's own messages: info level keeps them to `-v`.
- Drush or `dr` commands that start a progress bar without checking for work, so an empty run draws a `0/0` bar.
- A module with Drush commands that requires Drupal 11 or later and has `"drush/drush": "*"` (or no constraint) in `require-dev`: drupal.org CI's next-major job then installs Drush 15.x-dev, and every test that loads a command class fails with `Class "Drush\Commands\DrushCommands" not found`. Ask for `^13 || ^14`: Drush 12 can't be installed on Drupal 11, and Drupal 12 needs Drush 14. A module that still supports Drupal 10 can keep Drush 12 with `^12 || ^13 || ^14`.
- Deprecations raised inside a dependency's code, such as Drush 13's `DrushCommands` on core 11.5, worked around in the module's code or hidden by marking jobs allowed to fail: list them in a `.deprecation-ignore.txt` at the project root, each with a comment and a `@todo` for its upstream fix, and point CI at it with `DRUPAL_DEPRECATION_FILTER_CONFIG: '{"projectIgnoreFile":"$CI_PROJECT_DIR/.deprecation-ignore.txt"}'` in `.gitlab-ci.yml` ([gitlab_templates docs](https://project.pages.drupalcode.org/gitlab_templates/jobs/phpunit/#deprecations)). The module's own deprecations get fixed, not listed.
- APIs removed or deprecated in the next core major, or in the next major of Symfony components the code uses. Say in the review which versions were checked. For example, constraint validators without the `: void` return type on `validate()`, which Symfony 8 (Drupal 12) requires, and action plugins, including test modules' ones, whose `execute()` doesn't take `?object $object = NULL`, which Drupal 12's `ExecutableInterface` requires.
- Changes to the signature or purpose of released public methods (name, parameters, return type, documented exceptions) instead of a new method; adding an optional trailing parameter is fine, and constructors of services, plugins and controllers aren't public API. Check what "released" means for the PR's target branch: a release on that branch's own major version (`git tag --contains <commit that added it>`). A new major branch with no releases yet (e.g. `2.x` with only `8.x-1.*` tags) can change APIs from the earlier major, as long as the release notes list them.
- New `@deprecated` code or breaking changes without a change record: the `@trigger_error()` message and `@see` should link one (a draft is fine until the release), with the version that will first ship it.
- Tests that use `expectExceptionMessage()`, which PHPUnit 13 deprecates, instead of `expectExceptionObject()`; its replacement, `expectExceptionMessageIsOrContains()`, doesn't exist before PHPUnit 13.
- New uses of core's `text_with_summary` field type in tests or config, unless the code is about that type: core 11.5 deprecates it in the `text` module and moves it to a new `text_with_summary` module ([change record](https://www.drupal.org/node/3568381)), so creating the field fails on core's next minor and next major with `SchemaIncompleteException`. Suggest `text_long`.
- A contrib dependency that's only in `composer.json`, or a version constraint in `.info.yml`: drupal.org builds Composer requirements from `.info.yml`, and CI builds the test site from `composer.json` (`require-dev`).
- A new setting that changes existing sites' behavior, turned on in code rather than only in `config/install`.
- Constraint violations reported on the field list rather than the property they're about (`atPath()`).
- `#cache` or a `#lazy_builder` inside an `#attached['html_head']` item: core renders those items in isolation after the page's cacheability is final, so the cache metadata is lost and the lazy builder is never replaced. Put the cacheability on the render array that carries the attachment.
- Code for another module's routes, such as a route-name case, that was only tested with a hand-built `RouteMatch`: inbound path processors can rewrite paths before routing, so check which route the real router matches for the URL, with that module installed.
- A plugin class that replaces another module's plugin through an info alter hook, such as `hook_field_widget_info_alter()`, and adds third-party settings or other dependencies on its own module in code: every display or other config saved with the plugin then depends on that module, and uninstalling it deletes the config, not just its part. An element alter, such as `hook_field_widget_single_element_form_alter()`, or a separate plugin site builders choose avoids that, and also avoids the conflict when two modules replace the same plugin class.
- Code that runs without an optional module, such as a cron hook, an entity hook, or a service, that reads a constant from, calls a static method on, or instantiates a class extending another module's class, with no module check first (`moduleExists()`): loading that class fails with "Class not found" when the module isn't installed. `use`, `::class`, `instanceof`, and type declarations don't load the class. Kernel tests can load classes from modules that aren't installed, so a passing kernel test doesn't rule it out.

These are conventions most Drupal projects share. Where the project's own code or docs do it differently, the project wins (see "Conventions" in step 8).

## Admin UI text

- Form fields that take a value from an external service (an ID, key, URL or account name) without a `#description` saying where to find it, linking the service's docs, and a `#placeholder` showing the format.
- Setting descriptions that only say what a setting does. They should start with when to use it, in a site builder's terms, then say what it changes, with an example, and any downside (such as not checking Do Not Track or waiting for consent), linking the service's docs. Flag terms a site builder may not know, such as "multisite" or a setting's machine name.
- Tabs (local tasks), local actions, operations, or contextual links with multi-word titles where one word would be clear, as in core's Edit, Delete, Revisions, and Translate. Themes such as Claro and Gin collapse them into narrow menus, where long titles wrap. The longer name can go in the page title.

## Accessibility

For "Accessibility review":

- **Announcements:** visible changes made by JavaScript, such as filtered rows or results loaded with AJAX, announced with `Drupal.announce()` (`core/drupal.announce`).
- **Labels:** form elements hidden with CSS or given no `#title`, where `#title_display: 'invisible'` keeps the label for screen readers.
- **Twig:** ARIA and `role` attributes written into markup by hand, where the template's `attributes` object (or `create_attribute()`) lets other modules and themes change them.
- **Images:** image fields and media without required alt text, or `alt_field_required` turned off.
- **Translatable text:** UI text in JavaScript outside `Drupal.t()`, so screen reader announcements aren't translated.

## Security

For "Security review", if the `drupal-security-review` skill is installed, check the changed code against the vulnerability classes in its `references/review-methodology.md` ("Deep multi-agent sweep", items 1–6), and grade each finding as its "Complete the sink's source set" section says: trace every caller of a changed sink, such as a shared Twig template with `|raw`, and rate it by the least-privileged role that can supply the value. Use only those checks: the skill's sweep, exploit recordings and report are for full-site audits, not PR reviews.

## Dependency updates

When a site's PR updates a package in `composer.lock`, also check:

- The package's constraint in `composer.json` still allows older versions (e.g. `^1.0` after updating to 1.8.0), or the package isn't in `require` at all because it comes in through another package. A later `composer update` can then downgrade it, which breaks the site when the PR also dropped patches the older version needs. Ask for the constraint to be raised to the new version (`^1.8`), adding the package to `require` if needed.

## Site tooling

When a PR touches CI workflows, the Taskfile or DDEV config, also check:

- Taskfile includes from `vendor/` (e.g. Drainpipe's) without `optional: true`: `task` then fails to load before `composer install`, and in builds without dev dependencies.
- CI that installs Composer or JS dependencies inside DDEV without caching the downloads: point `COMPOSER_CACHE_DIR` and `YARN_CACHE_FOLDER` (or `npm_config_cache`) at absolute paths under `/var/www/html` in `.ddev/config.local.yaml`, cache those directories keyed on the lock file, and gitignore them. Caching Docker images isn't worth it: restoring them is slower than pulling them (ddev/github-action-setup-ddev#15).
