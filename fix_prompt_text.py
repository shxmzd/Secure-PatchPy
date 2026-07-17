from pathlib import Path

p = Path("securepatch/code_generator_real.py")
s = p.read_text(encoding="utf-8")

old = '''    prompt_text = (
        record.get("prompt")
        or record.get("Prompt")
        or record.get("task")
        or record.get("instruction")
        or ""
    )
'''

new = '''    prompt_text = (
        record.get("prompt_text")
        or record.get("prompt")
        or record.get("Prompt")
        or record.get("task")
        or record.get("instruction")
        or ""
    )
'''

if old not in s:
    print("Could not find the old prompt_text block. Open securepatch/code_generator_real.py and show me build_generation_prompt().")
else:
    s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    print("Updated code_generator_real.py to read prompt_text.")