from ranger.colorschemes.default import Default
from ranger.gui.color import default, normal, bold, reverse

BG = 235
GRAY = 245
FG = 223
RED = 167
GREEN = 142
YELLOW = 214
BLUE = 109
PURPLE = 175
AQUA = 108
ORANGE = 208


class Scheme(Default):
    progress_bar_color = BLUE

    def use(self, context):
        fg, bg, attr = Default.use(self, context)

        if context.reset:
            return fg, bg, attr

        if context.in_browser:
            fg, bg = FG, default
            attr = reverse if context.selected else normal

            if context.directory:
                fg = BLUE
                attr |= bold
            elif context.executable and not context.link:
                fg = GREEN
                attr |= bold
            if context.container:
                fg = RED
            if context.image:
                fg = PURPLE
            elif context.video or context.audio:
                fg = ORANGE
            elif context.document:
                fg = YELLOW
            if context.link:
                fg = AQUA if context.good else RED
            if context.empty or context.error:
                fg = RED
            if context.border:
                fg = GRAY
            if context.tag_marker and not context.selected:
                fg = RED
                attr |= bold
            if not context.selected and (context.cut or context.copied):
                fg = GRAY
            if context.main_column and context.marked:
                fg = YELLOW
                attr |= bold

        elif context.in_titlebar:
            if context.hostname:
                fg = RED if context.bad else GREEN
            elif context.directory:
                fg = BLUE
            elif context.link:
                fg = AQUA
            elif context.tab:
                fg = YELLOW if context.good else GRAY
            else:
                fg = FG

        elif context.in_statusbar:
            if context.permissions:
                fg = RED if context.bad else AQUA
            if context.message and context.bad:
                fg = RED
            if context.loaded:
                fg, bg = BG, BLUE

        return fg, bg, attr
