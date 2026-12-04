"""Shared by the add_*.py tools that add a chapter to the live book in place (rebuild.sh is off: it re-IDs quests).

Fresh IDs that can't collide with any in the book, a quest builder, banners from tools/gen_quest_art.py, and writing
the chapter file plus its text into lang/en_us.snbt (chapter title with the chapter titles, quest and reward text with
the quest text). Text is FTB's: &e etc. colour it, so a literal & must be written \\& (validate.py checks).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_book as bb  # noqa: E402
from add_pasture_jobs import banner, snbt_string  # noqa: E402
from snbt import Raw, dump, parse  # noqa: E402

Q = bb.Q
LANG = Q / 'lang' / 'en_us.snbt'
COIN = 'cobblemon:relic_coin'


def chapters():
    return {f.stem: (f, parse(f.read_text())) for f in sorted((Q / 'chapters').glob('*.snbt'))}


def dollars(amount):
    """A CobbleDollars reward as rewards.py writes them: (reward, its title)."""
    rid = bb.new_id()
    return ({'command': f'/cobbledollars give @s {amount}', 'feedback_message': '', 'icon': {'id': COIN}, 'id': rid,
             'permission_level': Raw('2'), 'silent': Raw('true'), 'type': 'command'},
            (f'reward.{rid}.title', f'{amount:,} CobbleDollars'))


class NewChapter:
    def __init__(self, filename, group, title, icon):
        self.filename, self.group, self.title, self.icon = filename, group, title, icon
        self.quests, self.images, self.lang = [], [], {}
        self.path = Q / 'chapters' / f'{filename}.snbt'
        self.existing = chapters()
        for f, c in self.existing.values():  # every ID in the book, so the new ones can't collide
            bb.USED.add(c['id'])
            for q in c['quests']:
                bb.USED.add(q['id'])
                for x in q.get('tasks', []) + q.get('rewards', []):
                    bb.USED.add(x['id'])
            for x in c.get('images', []) + c.get('quest_links', []):
                bb.USED.add(x['id'])

    def quest(self, x, y, icon, tasks, rewards, title, sub, desc, shape='circle', size=1.0, deps=(),
              optional=False, hide_lines=False):
        qid = bb.new_id()
        rs = []
        for r in rewards:
            if isinstance(r, tuple):  # (reward, (lang key, title)) from dollars()
                rs.append(r[0])
                self.lang[r[1][0]] = r[1][1]
            else:
                rs.append(r)
        q = {'icon': icon if isinstance(icon, dict) else {'id': icon}, 'id': qid, 'rewards': rs,
             'shape': shape, 'size': bb.d(size), 'tasks': tasks, 'x': bb.d(round(x, 2)), 'y': bb.d(round(y, 2))}
        if deps:
            q['dependencies'] = list(deps)
            if hide_lines:
                q['hide_dependency_lines'] = Raw('true')
        if optional:
            q['optional'] = Raw('true')
        self.quests.append(q)
        self.lang[f'quest.{qid}.title'] = title
        if sub:
            self.lang[f'quest.{qid}.quest_subtitle'] = sub
        self.lang[f'quest.{qid}.quest_desc'] = desc
        return qid

    def banner(self, name, x, y, height):
        self.images.append(banner(name, x, y, height))

    def write(self, order_index):
        cid = bb.new_id()
        ch = {'default_hide_dependency_lines': Raw('false'), 'default_quest_shape': '', 'filename': self.filename,
              'group': self.group, 'icon': self.icon if isinstance(self.icon, dict) else {'id': self.icon}, 'id': cid,
              'images': self.images, 'order_index': Raw(str(order_index)), 'quest_links': [], 'quests': self.quests}
        self.path.write_text(dump(ch) + '\n')
        lines = LANG.read_text().splitlines()
        first_chapter = next(i for i, l in enumerate(lines) if l.startswith('\tchapter.'))
        lines.insert(first_chapter, f'\tchapter.{cid}.title: {snbt_string(self.title)}')
        new = []
        for k, v in self.lang.items():
            if isinstance(v, list):
                new.append(f'\t{k}: [')
                new += [f'\t\t{snbt_string(s)}' for s in v]
                new.append('\t]')
            else:
                new.append(f'\t{k}: {snbt_string(v)}')
        first_quest = next(i for i, l in enumerate(lines) if l.startswith('\tquest.'))
        lines[first_quest:first_quest] = new
        LANG.write_text('\n'.join(lines) + '\n')
        return cid

    def remove(self):
        """Takes this chapter and its text back out, for --replace. Only before it's released: rebuilding gives its
        quests new IDs, which resets everyone's progress on them."""
        if not self.path.exists():
            return
        c = parse(self.path.read_text())
        ids = {c['id']} | {q['id'] for q in c['quests']} | {r['id'] for q in c['quests'] for r in q.get('rewards', [])}
        keys = {f'chapter.{c["id"]}.title'} | {f'{kind}.{i}.{part}' for i in ids for kind in ('quest', 'reward')
                                             for part in ('title', 'quest_subtitle', 'quest_desc')}
        out, skip = [], False
        for line in LANG.read_text().splitlines():
            if skip:
                skip = line != '\t]'
                continue
            key = line.strip().split(':', 1)[0]
            if line.startswith('\t') and not line.startswith('\t\t') and key in keys:
                skip = line.rstrip().endswith('[')
                continue
            out.append(line)
        LANG.write_text('\n'.join(out) + '\n')
        self.path.unlink()
        for k in [k for k, (f, ch) in self.existing.items() if f == self.path]:
            del self.existing[k]

    def next_order_index(self):
        """The end of this chapter's group."""
        return 1 + max(int(str(c['order_index'])) for f, c in self.existing.values() if c.get('group') == self.group)
