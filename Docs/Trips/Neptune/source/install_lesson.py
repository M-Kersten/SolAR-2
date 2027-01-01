"""Puts the lesson of Neptune and all its new words in a project.   python3 install_lesson.py PROJECT
The pictures come from build_neptune.py in Assets/Art/Lessons/Source~, and the stamps from Docs/UI/passport/build_stamps.py. When they are not in the project yet,
NEPTUNE_SLIDES and NEPTUNE_STAMPS say in which folders they are.
Adds lines to files that others work in too, and never replaces those. A second time it changes nothing."""
import os, re, shutil, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from neptune_words import SAID, PLACES, PHOTO, LESSON, LEARNED
root = os.path.join(sys.argv[1], ''); made = os.environ.get('NEPTUNE_SLIDES', root + 'Assets/Art/Lessons/Neptune/')
guid = lambda name: uuid.uuid5(uuid.NAMESPACE_URL, 'solar neptune lesson ' + name).hex
A = root + 'Assets/'; changed = []

def write(path, text):
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if old != text:
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8').write(text); changed.append(os.path.relpath(path, root))

# --- Pictures ---
model = open(A + 'Art/Lessons/Mercury/Mercury_Day.png.meta').read(); folder = open(A + 'Art/Lessons/Mercury.meta').read()
again = lambda text, name: re.sub(r'(?m)^guid: \w+', 'guid: ' + guid(name), text)
write(A + 'Art/Lessons/Neptune.meta', again(folder, 'folder')); write(A + 'Art/Lessons/Neptune/Dutch.meta', again(folder, 'folder nl'))
dutch = []
for slide in LESSON:
    for sub in ('', 'Dutch/'):
        name = sub + slide['picture'] + '.png'
        if not os.path.exists(made + name):
            if not sub: print('MISSING', name)
            continue
        to = A + 'Art/Lessons/Neptune/' + name; os.makedirs(os.path.dirname(to), exist_ok=True)
        if not os.path.exists(to) or open(to, 'rb').read() != open(made + name, 'rb').read(): shutil.copyfile(made + name, to); changed.append(os.path.relpath(to, root))
        write(to + '.meta', again(model, name))
        if sub: dutch.append(guid(name))

# --- The lesson ---
quoted = lambda text, indent=6: "'" + text.replace("'", "''").replace('\n\n', '\n\n\n' + ' ' * indent) + "'"
script = re.search(r'm_Script: .*', open(A + 'Settings/Lessons/Lesson_Mercury.asset').read()).group(0)
picture = lambda name: '{fileID: 2800000, guid: ' + guid(name + '.png') + ', type: 3}'
def voice(i):  # Only when somebody recorded it
    path = A + f'Art/Voices/Wubbo/Wubbo_Lesson_Neptune_{i + 1}.wav.meta'
    return '{fileID: 8300000, guid: ' + re.search(r'guid: (\w+)', open(path).read()).group(1) + ', type: 3}' if os.path.exists(path) else '{fileID: 0}'
text = f'''%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  {script}
  m_Name: Lesson_Neptune
  m_EditorClassIdentifier: Assembly-CSharp::LessonInfo
  Photo: {picture('Neptune_Last')}
  PhotoName: {quoted(PHOTO[0])}
  PhotoPart: .8
  Slides:
'''
for i, slide in enumerate(LESSON):
    text += f'''  - Title: {quoted(slide['title'][0])}
    Text: {quoted(slide['text'][0])}
    Voice: {voice(i)}
    Picture: {picture(slide['picture'])}
    Caption: {quoted(slide['caption'][0])}
'''
lesson = A + 'Settings/Lessons/Lesson_Neptune.asset'
part = re.search(r'PhotoPart: (\S+)', open(lesson).read()).group(1) if os.path.exists(lesson) else '.8'
write(lesson, text.replace('PhotoPart: .8', 'PhotoPart: ' + part)); write(lesson + '.meta', again(open(A + 'Settings/Lessons/Lesson_Mercury.asset.meta').read(), 'asset'))
# Uranus and Neptune had one page together. Now each has its own, with its own stamp: the last planet deserves one
STAMPS = os.environ.get('NEPTUNE_STAMPS', A + 'Art/Props/Textures/')
for name in ('Uranus', 'Neptune'):
    to = A + f'Art/Props/Textures/Stamp_{name}.png'
    if not os.path.exists(to) or open(to, 'rb').read() != open(STAMPS + f'Stamp_{name}.png', 'rb').read(): shutil.copyfile(STAMPS + f'Stamp_{name}.png', to); changed.append(os.path.relpath(to, root))
    write(to + '.meta', again(open(A + 'Art/Props/Textures/Stamp_Saturn.png.meta').read(), 'stamp ' + name))
path = A + 'Settings/Passport.asset'; t = open(path, encoding='utf-8').read(); both = '  - Title: URANUS & NEPTUNE\n'
if both in t:
    i = t.index(both); j = t.find('  - Title: ', i + 5); j = len(t) if j < 0 else j; trip = t[i:j]
    planets = re.findall(r'    - \{fileID: 11400000, guid: \w+, type: 2\}\n', trip); assert len(planets) == 2, trip
    one = lambda title, planet, stamp: re.sub(r'Stamp: .*', 'Stamp: {fileID: 2800000, guid: ' + guid('stamp ' + stamp) + ', type: 3}', trip.replace(both, f'  - Title: {title}\n').replace(''.join(planets), planet))
    neptune = one('NEPTUNE', planets[1], 'Neptune'); neptune = re.sub(r'StampAngle: .*', 'StampAngle: 5', neptune)
    neptune = re.sub(r"Learned: '.*?'\n", "Learned: '" + LEARNED[0].replace("'", "''").replace('\n', '\n\n      ') + "'\n", neptune, flags=re.S)
    neptune = re.sub(r'Lesson: .*', 'Lesson: {fileID: 11400000, guid: ' + guid('asset') + ', type: 2}', neptune)
    write(path, t[:i] + one('URANUS', planets[0], 'Uranus') + neptune + t[j:])
elif guid('asset') not in t: print('CHANGED the page of Neptune in the passport is not there')
# One page more on the sheet, and the one that waits for its stamp is on it twice: five rows of pages and one of photos
path = A + 'UI/Theme/PassportPages.renderTexture'; t = open(path).read(); write(path, re.sub(r'm_Height: 3120\b', 'm_Height: 3744', t))
path = A + 'Resources/Languages/Dutch.asset'; t = open(path).read(); new = ''.join('  - {fileID: 2800000, guid: ' + g + ', type: 3}\n' for g in dutch if g not in t); i = t.index('  Loudness: '); write(path, t[:i] + new + t[i:])

# --- Dutch ---
path = A + 'Settings/Languages/Dutch.txt'; lines = open(path, encoding='utf-8').read().split('\n')
plain = lambda text: text.replace('\n\n', ' ')
def put(section, pairs, after=None):
    """At the end of a section, or right after a line of it."""
    global lines
    start = next(i for i, l in enumerate(lines) if l.startswith('# ---- ' + section)); end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith('# ----')), len(lines))
    while lines[end - 1] == '': end -= 1
    if after is not None: end = lines.index(after, start, end) + 2
    for en, nl in pairs:
        if en in lines:
            k = lines.index(en)
            if lines[k + 1] != '> ' + nl: print('CHANGED', en[:50], '|', lines[k + 1][:60]); lines[k + 1] = '> ' + nl
            continue
        lines[end:end] = [en, '> ' + nl]; end += 2
nl = lambda text: text.replace('\n\n', '\\n\\n')
put('What they say: Neptune', [(en, d) for en, d, _ in SAID.values()])
put('Places', list(PLACES.items()), 'Dark storm')
own = [PHOTO] + [(plain(s[k][0]), nl(s[k][1])) for s in LESSON for k in ('title', 'text', 'caption')]
put('Longer pieces', [p for p in own if p[0] not in lines or p[0] not in ('What we changed', 'Try it at home')])
if 'URANUS & NEPTUNE' in lines: k = lines.index('URANUS & NEPTUNE'); lines[k:k + 2] = ['URANUS', '> URANUS', 'NEPTUNE', '> NEPTUNUS']
put('Longer pieces', [(LEARNED[0].replace('\n', ' '), LEARNED[1].replace('\n', '\\n'))], 'It is so dark here that one photo takes a long time.')
write(path, '\n'.join(lines))
print(len(changed), 'files changed'); print('\n'.join(changed[-12:]))
