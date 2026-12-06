"""Public Gradio entry point for the free Hugging Face ZeroGPU runtime."""

import os
from pathlib import Path

os.environ.setdefault("HF_HOME", str(Path(__file__).resolve().parent / ".cache" / "huggingface"))
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

# Import spaces before torch/transformers to enable ZeroGPU CUDA emulation.
import spaces
import gradio as gr

from generation import LocalGenerator, get_generator
from rag import NO_EVIDENCE, Retriever, build_messages, clean_question

retriever = Retriever()
zero_gpu = os.environ.get("SPACES_ZERO_GPU") == "1"
# ZeroGPU requires CUDA model placement during startup, before GPU functions run.
gpu_generator = LocalGenerator(device="cuda") if zero_gpu else None


@spaces.GPU(duration=30)
def generate_with_context(messages):
    generator = gpu_generator if gpu_generator is not None else get_generator()
    return generator.generate(messages)


def answer_question(question: str):
    question = clean_question(question or "")
    if not 3 <= len(question) <= 500:
        raise gr.Error("Enter a question between 3 and 500 characters long.")
    hits = retriever.search(question)
    if not hits:
        return NO_EVIDENCE, []
    answer = generate_with_context(build_messages(question, hits))
    sources = [
        {"id": i, "file": hit.chunk.source, "chunk": hit.chunk.number,
         "similarity": round(hit.score, 4), "passage": hit.chunk.text}
        for i, hit in enumerate(hits, 1)
    ]
    return answer, sources


with gr.Blocks(title="Retrieval-Augmented Generation_Dayan") as demo:
    gr.Markdown("# CampusRAG\n### Retrieval-Augmented Generation_Dayan\n"
                "Ask questions about a fictional campus. The assistant retrieves relevant "
                "document passages, then generates an English answer with Qwen2.5.")
    question = gr.Textbox(label="Your question", placeholder="How many days can I borrow library books?", lines=2, max_lines=4)
    submit = gr.Button("Ask the documents", variant="primary")
    gr.Examples([
        ["How many days can I borrow library books?"],
        ["What documents do I need for enrollment?"],
        ["How do I reset my portal password?"],
    ], inputs=question)
    answer = gr.Markdown(label="Answer", value="Your answer will appear here.")
    sources = gr.JSON(label="Retrieved sources")
    gr.Markdown("The documents are fictional. Check the retrieved passages: generated answers "
                "and citations may contain errors. Free hosting can sleep and GPU requests may queue.\n\n"
                "[Source code](https://github.com/Dayan-18/Retrieval-Augmented-Generation_Dayan) · "
                "[Dev.to article](https://dev.to/dayan_elvisjahuirapilco/building-a-rag-app-with-python-and-automated-deployment-to-hugging-face-4ofk)")
    submit.click(answer_question, inputs=question, outputs=[answer, sources], api_name="ask", concurrency_limit=1)
    question.submit(answer_question, inputs=question, outputs=[answer, sources], api_name=False, concurrency_limit=1)

if __name__ == "__main__":
    demo.queue(max_size=20).launch(server_name="0.0.0.0", server_port=7860, show_error=True)
