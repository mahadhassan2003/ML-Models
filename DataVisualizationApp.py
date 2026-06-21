import gradio as gr
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
from PIL import Image

# Function to load dataset
def load_dataset(file):
    if file is None:
        return "Please upload a CSV file.", None
    try:
        df = pd.read_csv(file)
        # Check if the dataset has at least 2 columns
        if len(df.columns) < 2:
            return "Dataset must have at least 2 columns for plotting.", None
        return df.head().to_html(), df
    except Exception as e:
        return f"Error loading file: {str(e)}", None

# Function to generate plot
def generate_plot(df, plot_type):
    if df is None:
        return "No dataset loaded."
    
    # Automatically detect the first two columns
    columns = df.columns.tolist()
    x_column = columns[0]  # First column for X-axis
    y_column = columns[1]  # Second column for Y-axis
    
    plt.figure(figsize=(10, 6))
    
    try:
        if plot_type == "Scatter":
            sns.scatterplot(data=df, x=x_column, y=y_column)
        elif plot_type == "Line":
            sns.lineplot(data=df, x=x_column, y=y_column)
        elif plot_type == "Histogram":
            sns.histplot(data=df, x=x_column)
        elif plot_type == "Boxplot":
            sns.boxplot(data=df, x=x_column, y=y_column)
        
        plt.title(f"{plot_type} of {y_column} vs {x_column}" if y_column else f"{plot_type} of {x_column}")
        plt.xlabel(x_column)
        plt.ylabel(y_column if y_column else "Count")
        
        # Save plot to bytes buffer
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        img = Image.open(buf)
        img_buf = io.BytesIO()
        img.save(img_buf, format="PNG")
        img_str = base64.b64encode(img_buf.getvalue()).decode()
        plt.close()
        
        return f'<img src="data:image/png;base64,{img_str}" />'
    except Exception as e:
        plt.close()
        return f"Error generating plot: {str(e)}"

# Gradio interface
with gr.Blocks() as demo:
    gr.Markdown("# Dataset Visualization App")
    gr.Markdown("Upload a CSV file and generate visualizations using Matplotlib and Seaborn.")
    
    with gr.Row():
        file_input = gr.File(label="Upload CSV File", file_types=[".csv"])
    
    dataset_preview = gr.HTML(label="Dataset Preview")
    df_state = gr.State()  # To store the DataFrame
    
    with gr.Row():
        plot_type = gr.Dropdown(
            choices=["Scatter", "Line", "Histogram", "Boxplot"],
            label="Select Plot Type",
            value="Scatter"
        )
    
    plot_button = gr.Button("Generate Plot")
    plot_output = gr.HTML(label="Generated Plot")
    
    # When file is uploaded, update the dataset preview and state
    file_input.change(
        fn=load_dataset,
        inputs=file_input,
        outputs=[dataset_preview, df_state]
    )
    
    # Generate plot when button is clicked
    plot_button.click(
        fn=generate_plot,
        inputs=[df_state, plot_type],
        outputs=plot_output
    )

demo.launch()