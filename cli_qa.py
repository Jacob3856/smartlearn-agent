import os
import argparse
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

MISSING = "The text does not provide this information."

# TODO: 换成你们真实可用的 OpenRouter 模型 ID（课程占位 ID 会报 400）
MODEL = "qwen/qwen3.5-flash-02-23"


def read_text():
    print("请粘贴文本（输入 END 结束）：")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def split_paragraphs(text):
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def number_paragraphs(paragraphs):
    numbered = []
    for i, para in enumerate(paragraphs, 1):
        numbered.append(f"[Paragraph {i}]\n{para}")
    return "\n\n".join(numbered)


def ask_question(numbered_text, question):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise SystemExit("OPENROUTER_API_KEY is missing. Add it to .env and try again.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    system_prompt = """You are a precise research assistant.

Rules:
1. Answer ONLY using information from the provided text.
2. After EVERY claim, add a citation in the format [Paragraph X].
3. If a sentence uses information from multiple paragraphs, cite all of them.
4. If the text does not contain the answer, reply exactly:
   'The text does not provide this information.'
5. Do NOT add any information beyond what is in the text.

Example:
If the text says:
[Paragraph 1] The sky is blue.
[Paragraph 2] Grass is green.

And the question is: 'What color is the sky?'
Your answer should be: 'The sky is blue [Paragraph 1].'
"""

    user_prompt = f"""Here is the text:

{numbered_text}

Question: {question}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    return response.choices[0].message.content


def main():
    parser = argparse.ArgumentParser(description="CLI Q&A Tool")
    parser.add_argument("--file", help="Path to a text file (instead of pasting)")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read()
        print(f"已从文件 {args.file} 读取文本。")
    else:
        text = read_text()

    paragraphs = split_paragraphs(text)
    if not paragraphs:
        raise SystemExit("No text was provided. Paste text or choose a non-empty file.")
    print(f"\n检测到 {len(paragraphs)} 个段落。")

    numbered_text = number_paragraphs(paragraphs)

    print("你可以连续提问，输入 quit 退出。\n")
    while True:
        question = input("请输入你的问题（quit 退出）：")
        if question.strip().lower() == "quit":
            print("再见！")
            break
        print("\n正在思考...\n")
        answer = ask_question(numbered_text, question)
        print("回答：")
        print(answer)
        print()


if __name__ == "__main__":
    main()
