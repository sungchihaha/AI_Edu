# Vendored Font Awesome 4.7.0

Copied unchanged from the `wagtailfontawesome` 1.1.4 package (MIT,
https://gitlab.com/alexgleason/wagtailfontawesome):
`css/fontawesome.css` and `fonts/*`.

Font Awesome 4.7.0 license: Font under SIL OFL 1.1, CSS under MIT
(http://fontawesome.io/license).

The package was removed because it no longer imports on Python 3.12
(`pkg_resources` is missing). The files keep the same static path, so the
site still renders the same `<link>`. See notes/decisions.md D17.
