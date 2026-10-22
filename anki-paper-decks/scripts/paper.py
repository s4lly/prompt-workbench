#!/usr/bin/env python3
"""Static highlighting and Paper layout helpers. Does not open or edit Anki."""
import argparse
import html
import json
import re
from pathlib import Path
from html.parser import HTMLParser

from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.token import Token

ROOT = Path(__file__).resolve().parent.parent


class TextReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, value):
        self.parts.append(value)


def code_text(markup):
    parser = TextReader()
    parser.feed(markup)
    return ''.join(parser.parts)


def highlight_code(source, language='typescript'):
    """Preserve source exactly, including leading/trailing whitespace."""
    if re.search(r'\{\{c\d+::', source):
        raise ValueError('Keep cloze markers out of the syntax tokenizer.')
    if '\r' in source:
        raise ValueError('Normalize CRLF/CR to LF explicitly before highlighting.')
    lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    tokens = list(lex(source, lexer))
    if ''.join(value for _, value in tokens) != source:
        raise ValueError('Lexer changed code text.')
    groups = [(Token.Comment, 'comment'), (Token.Keyword, 'kw'),
              (Token.Literal.String, 'str'), (Token.Literal.Number, 'num'),
              (Token.Operator, 'op'), (Token.Name.Builtin, 'builtin'),
              (Token.Name.Tag, 'kw'), (Token.Name.Attribute, 'builtin')]
    parts = []
    for token, value in tokens:
        name = next((name for family, name in groups if token in family), None)
        escaped = html.escape(value)
        parts.append(f'<span class="syn-{name}">{escaped}</span>' if name else escaped)
    result = '<pre><code>' + ''.join(parts) + '</code></pre>'
    if code_text(result) != source:
        raise ValueError('Highlighted HTML changed code text.')
    return result


def stylesheet():
    return (ROOT / 'templates/paper.css').read_text()


def wrap_field(content, topic, side, kind='basic'):
    """For inspected standard Basic/Cloze templates only; content is trusted HTML."""
    if side not in ('front', 'back') or kind not in ('basic', 'cloze'):
        raise ValueError('Expected front/back and basic/cloze.')
    extra = ''
    if side == 'back' and kind == 'basic':
        extra = '.paper-front {display:none !important;} hr#answer {display:none !important;}'
    label = html.escape(topic) if side == 'front' else 'Answer'
    body_class = 'question' if side == 'front' else 'answer'
    return (f'<style>{stylesheet()}{extra}</style><main class="sheet paper-{side}">'
            f'<div class="label">{label}</div><div class="{body_class}">{content}</div></main>')


def render_blocks(blocks):
    result = []
    for block in blocks:
        kind = block['type']
        if kind == 'code':
            result.append(highlight_code(block['text'], block.get('language', 'typescript')))
        elif kind == 'text':
            result.append('<p>' + html.escape(block['text']).replace('\n', '<br>') + '</p>')
        elif kind == 'html':
            result.append(block['html'])  # Agent must supply sanitized HTML.
        else:
            raise ValueError(f'Unknown block type: {kind}')
    return ''.join(result)


def preview(cards, output):
    documents = []
    sections = []
    for index, card in enumerate(cards):
        frames = []
        for side in ('front', 'back'):
            content = render_blocks(card[side])
            body = wrap_field(content, card['topic'], side, card.get('kind', 'basic'))
            documents.append(body)
            label = html.escape(f'{card["title"]}: {side}', quote=True)
            frames.append(f'<iframe sandbox title="{label}" data-doc="{len(documents)-1}"></iframe>')
        sections.append(f'<section><h2>{index+1}. {html.escape(card["title"])}</h2>'
                        '<div class="pair">' + ''.join(frames) + '</div></section>')
    payload = json.dumps(documents).replace('<', '\\u003c')
    output.write_text('''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Paper card previews</title><style>
body{font:16px system-ui;background:#e7ebef;color:#1e293b;margin:20px}
h1{font-size:24px}h2{font-size:16px}.pair{display:flex;flex-wrap:wrap;gap:16px}
iframe{width:375px;max-width:100%;height:650px;border:1px solid #94a3b8;border-radius:12px;background:white}
section{margin-bottom:28px}label{margin-right:16px}select{font:inherit}
</style><h1>Paper card previews</h1>
<p>Question and answer examples. This preview does not run Anki's cloze engine or native gestures.</p>
<label>Width <select id="width"><option>320</option><option selected>375</option><option>430</option></select></label>
<label><input id="night" type="checkbox"> Night mode</label>
''' + ''.join(sections) + '<script>const documents=' + payload + ''';
function render(){
 const night=document.getElementById('night').checked;
 const width=document.getElementById('width').value;
 for(const frame of document.querySelectorAll('iframe')){
  frame.style.width=width+'px';
  frame.srcdoc='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body class="card '+(night?'nightMode':'')+'">'+documents[Number(frame.dataset.doc)]+'</body>';
 }
}
document.getElementById('width').addEventListener('change',render);
document.getElementById('night').addEventListener('change',render);render();
</script></html>''')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    h = commands.add_parser('highlight', help='Convert a UTF-8 code file to highlighted HTML.')
    h.add_argument('input', type=Path)
    h.add_argument('--language', default='typescript')
    h.add_argument('--output', required=True, type=Path)
    p = commands.add_parser('preview', help='Render the cards JSON format used in examples/cards.json.')
    p.add_argument('input', type=Path)
    p.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.command == 'highlight':
        args.output.write_text(highlight_code(args.input.read_text(), args.language))
    else:
        preview(json.loads(args.input.read_text()), args.output)
    print(args.output.resolve())


if __name__ == '__main__':
    main()
