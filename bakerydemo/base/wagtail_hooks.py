from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from bakerydemo.breads.models import Country, BreadIngredient, BreadType
from bakerydemo.base.models import People, FooterText

'''
The snippet models below are grouped into custom admin menu items
("Bread Categories", "Bakery Misc") rather than the default Snippets section.
`wagtail.contrib.modeladmin` was removed in Wagtail 6.0; this uses the core
SnippetViewSet / SnippetViewSetGroup instead (see notes/decisions.md D2).
'''


class BreadIngredientViewSet(SnippetViewSet):
    model = BreadIngredient
    search_fields = ('name', )


class BreadTypeViewSet(SnippetViewSet):
    model = BreadType
    search_fields = ('title', )


class BreadCountryViewSet(SnippetViewSet):
    model = Country
    search_fields = ('title', )


class BreadMenuGroup(SnippetViewSetGroup):
    menu_label = 'Bread Categories'
    menu_icon = 'folder-open-inverse'
    menu_order = 200  # will put in 3rd place (000 being 1st, 100 2nd)
    items = (BreadIngredientViewSet, BreadTypeViewSet, BreadCountryViewSet)


class PeopleViewSet(SnippetViewSet):
    model = People
    menu_label = 'People'
    icon = 'group'
    list_display = ('first_name', 'last_name', 'job_title', 'thumb_image')
    list_filter = ('job_title', )
    search_fields = ('first_name', 'last_name', 'job_title')


class FooterTextViewSet(SnippetViewSet):
    model = FooterText
    search_fields = ('body',)


class BakeryMenuGroup(SnippetViewSetGroup):
    menu_label = 'Bakery Misc'
    menu_icon = 'cogs'
    menu_order = 300  # will put in 4th place (000 being 1st, 100 2nd)
    items = (PeopleViewSet, FooterTextViewSet)


register_snippet(BreadMenuGroup)
register_snippet(BakeryMenuGroup)
