import os
import subprocess
import ollama

def get_staged_diff():
    result = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None

def generate_commit_message(diff):
    ollama_host = os.environ.get("OLLAMA_HOST", "http://host.docker.internal:11434")

    prompt = f"""
    You are a professional developer. Analyze the following git diff and write a concise,
    meaningful commit message using the Conventional Commits format.
    Use one of the following types:
    - feat: for new features
    - fix: for bug fixes
    - docs: for documentation changes
    - style: for changes that do not affect the meaning of the code (white-space, formatting, etc)
    - refactor: for code changes that neither fix a bug nor add a feature
    - chore: for routine tasks (updates, etc)
    Format: <type>: <description in English>

    Respond ONLY with the commit message text, no other talk.

    Changes:
    {diff}
    """

    try:
        response = ollama.Client(host=ollama_host).generate(
            model='llama3',
            prompt=prompt
        )
        return response['response'].strip()
    except Exception as e:
        return f"Ollama error: {e}"

def main():
    diff = get_staged_diff()

    if not diff:
        print("📭 No files in stage.")
    else:
        print("🪄 Generating commit message...")
        message = generate_commit_message(diff)

        print("\n" + "="*30)
        print("COMMIT MESSAGE:")
        print("-" * 30)
        print(message)
        print("="*30)

if __name__ == "__main__":
    main()
