"""第6回: 用語集と各回の要点を MCP サーバーとして公開する。

使い方:
    uv run python -m app.mcp_agent --list-tools     # このサーバーが公開するツールを一覧する（APIキー不要）
    uv run python -m app.mcp_server --http          # Streamable HTTP で起動する（http://127.0.0.1:8000/mcp）

引数なしで実行すると stdio（標準入出力）で待ち受ける。これは MCP クライアント（app.mcp_agent など）が
サブプロセスとして起動する使い方なので、手で実行すると入力待ちのまま止まって見える。

第3回では tools.py の関数を agent.py に直接登録した。MCP サーバーにすると、同じ関数を
エージェントのプログラム（app/mcp_agent.py）からも、MCP に対応したほかのソフトウェアからも、
共通の手順で使えるようになる。
"""

import argparse
import json
import random

from mcp.server.mcpserver import MCPServer

from app import tools

# サーバーの名前と説明。クライアントに表示される（設定ファイル側のキー "glossary" とは別物）
server = MCPServer(
    "aie2026-glossary",
    instructions="AIE2026（AIエンジニアリング実践講座）の用語集と各回の要点を提供する。",
)

# 第3回と同じ関数を、そのまま MCP のツールとして公開する。docstring と型ヒントが説明文になる
server.tool()(tools.search_glossary)

# TODO(宿題・基礎): get_lecture_summary も公開しよう

MAX_QUIZ_QUESTIONS = 5


# 宿題・実装: 新しいツールを @server.tool() で公開する。
# 引数が範囲外のときは例外にせず、直し方が分かるメッセージを return で返す
@server.tool()
def make_quiz(lecture: int, num_questions: int = 3) -> str:
    """指定した回（1始まりの整数）の用語から、復習用のクイズを作って返す。

    「第3回のクイズを出して」のように、復習問題を求められたときに使う。
    lecture と num_questions（問題数、既定は3）は、ユーザーが指定した値をそのまま渡すこと。
    範囲外かどうかはこのツールが判定し、理由と直し方を返す。
    結果の answer は、ユーザーが答えるまで見せないこと。
    """
    glossary = tools.load_glossary()
    available = sorted({e["lecture"] for e in glossary})
    if lecture not in available:
        return (
            f"第{lecture}回の用語は用語集にないため、クイズを作れません。"
            f"クイズを作れる回: {', '.join(f'第{n}回' for n in available)}。"
            "この中から回を選んで、もう一度呼んでください。"
        )
    if not 1 <= num_questions <= MAX_QUIZ_QUESTIONS:
        return (
            f"問題数 {num_questions} は範囲外です。"
            f"num_questions は 1〜{MAX_QUIZ_QUESTIONS} の整数で指定してください。"
        )

    terms = [e for e in glossary if e["lecture"] == lecture]
    picked = random.sample(terms, min(num_questions, len(terms)))
    quiz = []
    for e in picked:
        definition = e["definition"]
        for name in [e["term"], *e["aliases"]]:
            definition = definition.replace(name, "＿＿")
        quiz.append({"question": f"次の説明に当てはまる用語は？「{definition}」", "answer": e["term"]})
    return json.dumps({"lecture": lecture, "quiz": quiz}, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="用語集 MCP サーバー")
    parser.add_argument("--http", action="store_true", help="Streamable HTTP で起動する（既定は stdio）")
    args = parser.parse_args()
    if args.http:
        print("MCP サーバーを http://127.0.0.1:8000/mcp で起動します（Ctrl+C で停止）")
        server.run(transport="streamable-http")
    else:
        # stdio では標準出力がプロトコルの通信路になるので、print してはいけない
        server.run()


if __name__ == "__main__":
    main()
