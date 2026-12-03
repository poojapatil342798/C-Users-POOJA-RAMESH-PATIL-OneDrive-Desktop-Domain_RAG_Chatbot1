

\# 📚 Domain-Specific RAG Chatbot



An AI-powered PDF Question Answering System using Retrieval-Augmented Generation (RAG), FAISS, Sentence Transformers, Groq LLM, and Streamlit.



\## 📌 Project Overview



The Domain-Specific RAG Chatbot allows users to upload PDF documents and ask questions based on their content.



The system extracts text from PDFs, divides it into smaller chunks, converts the chunks into vector embeddings, and stores them in a FAISS vector database.



When a user asks a question, the system retrieves relevant document sections and uses a Large Language Model (LLM) to generate a context-based answer.



\## 🎯 Objectives



\- Build an intelligent PDF question-answering system.

\- Extract and process text from PDF documents.

\- Implement semantic search using vector embeddings.

\- Retrieve relevant information using FAISS.

\- Generate context-aware answers using an LLM.

\- Display source documents and page references.

\- Evaluate retrieval performance.

\- Provide an interactive Streamlit dashboard.



\## ✨ Features



\- Multiple PDF upload

\- Automatic PDF text extraction

\- Text chunking with overlap

\- Sentence Transformer embeddings

\- FAISS vector database

\- Semantic document retrieval

\- Groq-powered AI answers

\- Source filename and page citations

\- Chat history management

\- Individual PDF removal

\- Response-time analytics

\- RAG evaluation dashboard

\- Downloadable chat history

\- Downloadable PDF project report



\## 🛠️ Technologies Used



| Technology | Purpose |

|---|---|

| Python | Programming language |

| Streamlit | Web application interface |

| PyPDF | PDF text extraction |

| LangChain Text Splitters | Text chunking |

| Sentence Transformers | Text embeddings |

| FAISS | Vector similarity search |

| Groq API | Large Language Model |

| Pandas | Data processing |

| Plotly / Streamlit Charts | Analytics |

| ReportLab | PDF report generation |

| Git and GitHub | Version control |



\## 🏗️ System Architecture



1\. User uploads PDF documents.

2\. PDF text is extracted page by page.

3\. Extracted text is divided into chunks.

4\. Sentence Transformer generates embeddings.

5\. FAISS stores and searches the embeddings.

6\. User submits a question.

7\. Relevant chunks are retrieved.

8\. Retrieved context is passed to the Groq LLM.

9\. The LLM generates a grounded answer.

10\. The application displays the answer and source information.



\## 📂 Project Structure



```text

Domain\_RAG\_Chatbot1/

│

├── app.py

├── document\_loader.py

├── text\_chunker.py

├── vector\_store.py

├── prompt.py

├── rag\_pipeline.py

├── report\_generator.py

├── requirements.txt

├── .env

├── .gitignore

│

├── documents/

│

└── tests/

&#x20;   ├── \_\_init\_\_.py

&#x20;   ├── test\_document\_loader.py

&#x20;   ├── test\_text\_chunker.py

&#x20;   ├── test\_vector\_store.py

&#x20;   ├── test\_rag\_pipeline.py

&#x20;   ├── test\_questions.csv

&#x20;   ├── evaluate.py

&#x20;   └── evaluation\_report.csv

```



\## ⚙️ Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

```



\### 2. Open the project folder



```bash

cd Domain\_RAG\_Chatbot1

```



\### 3. Create a virtual environment



```bash

python -m venv .venv

```



\### 4. Activate the environment



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 5. Install dependencies



```bash

pip install -r requirements.txt

```



\### 6. Configure the Groq API key



Create a `.env` file in the project root:



```env

GROQ\_API\_KEY=your\_groq\_api\_key

```



Never upload your actual API key to GitHub.



\### 7. Run the application



```bash

streamlit run app.py

```



\## 🧪 Model Evaluation



The project includes a retrieval evaluation module.



Run:



```bash

python -m tests.evaluate

```



The evaluation module checks whether relevant keywords are present in retrieved document chunks and generates an evaluation report.



\## 📊 Performance Analytics



The application provides:



\- Number of uploaded PDFs

\- Total pages processed

\- Number of generated text chunks

\- Number of questions answered

\- Average response time

\- Fastest response time

\- Retrieval evaluation results



\## 🔮 Future Enhancements



\- Support for Word documents and text files

\- Improved retrieval using reranking

\- Conversation-aware question answering

\- Authentication and user management

\- Persistent vector database storage

\- Cloud deployment

\- More comprehensive answer-quality evaluation



\## 👩‍💻 Author



\*\*Pooja Patil\*\*



B.E. Artificial Intelligence and Machine Learning Student



\## 📜 License



This project is developed for educational and academic purposes.



\### Step 3: Save the file



Press `Ctrl + S`.



\*\*Important:\*\* Replace `YOUR\_GITHUB\_REPOSITORY\_URL` with your actual GitHub repository URL before publishing. Also verify the project structure and technologies against your actual files.



Tell me when saved.

