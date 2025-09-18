import gradio as gr
from .pages import build_page, chat_with_data

# ----------------- Gradio UI -----------------
def get_ui(df):
    custom_css = """
    .tall-chat {
        height: 875px !important;
        min-height: 875px !important;
    }
    .instructions-markdown {
        font-size: 1.25rem !important;
        line-height: 1.7;
    }
    """
    
    with gr.Blocks(css=custom_css) as demo:
        gr.HTML("""
        <div style="text-align: center; margin: 20px 0; position: relative;">
            <h1 style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                font-size: 3rem;
                font-weight: bold;
                margin: 0;
                padding: 10px;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            ">
                Telecom Churn Multi-Page Dashboard
            </h1>
        </div>
        """)
        
        with gr.Accordion("Instructions", open=False):
            gr.Markdown(
                """
                ## How to Use This Dashboard
                ### Getting Started
                1. Select a page from the dropdown menu to view different visualizations.
                2. Each page contains 4 plots focused on different aspects of telecom customer data.

                ### Exploring Visualizations
                - Hover over plots to see detailed information.
                - Click and drag on plots to zoom in on specific areas.
                - Double-click to reset the view.

                ### Using the Chat
                - Ask questions about the current page or visualizations.
                - The AI assistant will provide insights based on the data shown.
                - Example: "What factors correlate with customer churn?"
                """,
                elem_classes=["instructions-markdown"]
            )

        with gr.Row():
            # LEFT: Pages & 4 plots (2x2)
            with gr.Column(scale=2):
                page_choice = gr.Dropdown(
                    choices=[
                        "Page 1 • Demographics",
                        "Page 2 • Geography & Tenure",
                        "Page 3 • Core Services",
                        "Page 4 • Security & Support",
                        "Page 5 • Streaming & Data",
                        "Page 6 • Billing & Status",
                    ],
                    value="Page 1 • Demographics",
                    label="Select Page"
                )

                with gr.Row():
                    plot1 = gr.Plot(label="Cell 1,1")
                    plot2 = gr.Plot(label="Cell 1,2")
                with gr.Row():
                    plot3 = gr.Plot(label="Cell 2,1")
                    plot4 = gr.Plot(label="Cell 2,2")

                # Holds the matrix lines we'll pass to chat
                matrix_state = gr.State([])

                def on_page_change(page_label):
                    f1, f2, f3, f4, m = build_page(df, page_label)
                    return f1, f2, f3, f4, m

                page_choice.change(
                    fn=on_page_change,
                    inputs=page_choice,
                    outputs=[plot1, plot2, plot3, plot4, matrix_state]
                )

                # Initialize default page on load
                demo.load(
                    fn=on_page_change,
                    inputs=page_choice,
                    outputs=[plot1, plot2, plot3, plot4, matrix_state]
                )

            # RIGHT: Chat
            with gr.Column(scale=1):
                chatbot = gr.Chatbot(label="Chat", elem_classes="tall-chat")
                
                msg = gr.Textbox(
                    label="Your Message",
                    placeholder="Ask about the current page/plots…",
                    lines=1  
                )
                send = gr.Button("Send")

                # Hitting Enter will also send
                msg.submit(
                    fn=chat_with_data,
                    inputs=[msg, chatbot, page_choice, matrix_state],
                    outputs=[msg, chatbot]
                )

                # Clicking the button still works
                send.click(
                    fn=chat_with_data,
                    inputs=[msg, chatbot, page_choice, matrix_state],
                    outputs=[msg, chatbot]
                )

    return demo
