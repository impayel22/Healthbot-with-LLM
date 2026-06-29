from dash import Dash, html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import openai
import os
import random
from openai.error import RateLimitError  

# Initialize OpenAI API
openai.api_key = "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"

# Define healthcare-related knowledge base (simulate retrieval from database)
healthcare_knowledge_base = [
    "What is COVID-19? COVID-19 is a respiratory illness caused by the SARS-CoV-2 virus.",
    "What are the symptoms of a heart attack? Common symptoms include chest pain, shortness of breath, and fatigue.",
    "How can I reduce stress? Regular exercise, meditation, and healthy social interactions are good ways to manage stress.",
    "What is diabetes? Diabetes is a disease that affects how your body uses blood sugar (glucose)."
]

# Initialize the Dash app
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Define common navigation layout
def navbar():
    return dbc.NavbarSimple(
        brand="HealthcareBot",
        brand_href="/",
        color="dark",
        dark=True,
        className="mb-4"
    )

# Chat Layout with Healthcare Context
def chat_layout():
    return html.Div(className="chat-container", children=[
        html.H2("HealthcareBot", className="chat-title"),
        html.Div(id='chat_history', className='chat-history'),

        html.Div(className="input-container", children=[
            dcc.Input(
                id='chat_input',
                type='text',
                placeholder='Ask a healthcare question...',
                className='input-box'
            ),
            html.Button('Send', id='chat_button', n_clicks=0, className='button')
        ]),

        dcc.Loading(
            id="loading-spinner",
            type="circle",
            children=html.Div(id='chat_output', className='output-box')
        )
    ])

# Layout with Navbar for Navigation
app.layout = html.Div([
    navbar(),
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content', style={'padding': '20px'})
])

# Update page layout based on URL
@app.callback(Output('page-content', 'children'), [Input('url', 'pathname')])
def display_page(pathname):
    if pathname == '/chat':
        return chat_layout()
    return chat_layout()  # Default to chat layout

# Simulate Retrieval Augmented Generation (RAG)
def retrieve_relevant_info(user_query):
    relevant_info = random.choice(healthcare_knowledge_base)
    return relevant_info

# Callback for Chat Interface
@app.callback(
    Output('chat_history', 'children'),
    [Input('chat_button', 'n_clicks')],
    [State('chat_input', 'value'), State('chat_history', 'children')]
)
def chat_with_llm(n_clicks, user_message, current_chat_history):
    if n_clicks > 0 and user_message:
        try:
            # Retrieve relevant information
            retrieved_info = retrieve_relevant_info(user_message)

            # Construct prompt for ChatGPT
            prompt = f"User asked: {user_message}\nHealthcare information: {retrieved_info}\nAnswer based on the information above:"

            # Get the bot's response
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}]
            )
            bot_message = response['choices'][0]['message']['content'].strip()

            # Update chat history
            new_chat_history = current_chat_history or []
            new_chat_history.extend([
                html.Div(f"User: {user_message}", className='chat-message-user'),
                html.Div(f"Bot: {bot_message}", className='chat-message-bot')
            ])

            return new_chat_history

        except RateLimitError:
            return [html.Div("You have exceeded your quota. Please try again later.", className='error-message')]

    return current_chat_history or []

# Run the Application
if __name__ == '__main__':
    app.run_server(debug=True)
