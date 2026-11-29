
# import os
# import glob
# import json
# import hashlib
# import pandas as pd
# import streamlit as st
# import re

# # from ollama import chat

# from langchain_core.documents import Document
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# # from langchain_ollama import OllamaEmbeddings
# from langchain_chroma import Chroma

# from openai import OpenAI
# from langchain_huggingface import HuggingFaceEmbeddings

# # =========================================================
# # 1. CONFIGURATION
# # =========================================================

# st.set_page_config(
#     page_title="ORBIT",
#     page_icon="📁",
#     layout="wide"
# )

# DATA_DIR = "Data"
# CHROMA_DIR = "chroma_db"

# COLLECTION_NAME = "ORBIT_admin_documents"

# # KONEKTIKA CONFIGURATION
# LLM_MODEL = "konektika-thinking"
# KONEKTIKA_BASE_URL = "https://konektika.web.id/v1"

# try:
#     api_key = st.secrets["KONEKTIKA_API_KEY"]
# except (KeyError, FileNotFoundError):
#     api_key = os.getenv("KONEKTIKA_API_KEY")

# if not api_key:
#     st.error("KONEKTIKA_API_KEY belum dikonfigurasi.")
#     st.stop()

# client = OpenAI(
#     api_key=api_key,
#     base_url="https://konektika.web.id/v1"
# )

# if not api_key:
#     st.error("KONEKTIKA_API_KEY belum dikonfigurasi.")
#     st.stop()

# client = OpenAI(
#     api_key=api_key,
#     base_url=KONEKTIKA_BASE_URL
# )

# # EMBEDDING CONFIGURATION
# EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# CHUNK_SIZE = 1000
# CHUNK_OVERLAP = 150

# # =========================================================
# # 2. KONEKTIKA LLM FUNCTIONS
# # =========================================================

# def ask_konektika(messages, response_format=None):

#     params = {
#         "model": LLM_MODEL,
#         "messages": messages,
#         "stream": False
#     }

#     if response_format:
#         params["response_format"] = response_format

#     response = client.chat.completions.create(**params)

#     return response.choices[0].message.content or ""


# def stream_konektika(messages):

#     response = client.chat.completions.create(
#         model=LLM_MODEL,
#         messages=messages,
#         stream=True
#     )

#     for chunk in response:

#         if not chunk.choices:
#             continue

#         content = chunk.choices[0].delta.content

#         if content:
#             yield content

# # =========================================================
# # 2. LOAD PDF AND EXCEL FILES
# # =========================================================

# @st.cache_data(show_spinner=False)
# def load_all_data():

#     pdf_docs = []
#     excel_data = {}

#     if not os.path.exists(DATA_DIR):
#         return pdf_docs, excel_data, [], []

#     files = [
#         os.path.join(DATA_DIR, f)
#         for f in os.listdir(DATA_DIR)
#         if os.path.isfile(os.path.join(DATA_DIR, f))
#     ]

#     pdf_files = [
#         f for f in files
#         if f.lower().endswith(".pdf")
#     ]

#     excel_files = [
#         f for f in files
#         if f.lower().endswith((".xlsx", ".xls"))
#         and not os.path.basename(f).startswith("~$")
#     ]

#     # -----------------------------
#     # LOAD PDF
#     # -----------------------------

#     for file_path in pdf_files:

#         try:
#             loader = PyPDFLoader(file_path)
#             loaded_docs = loader.load()

#             for doc in loaded_docs:
#                 doc.metadata["file_type"] = "PDF"
#                 doc.metadata["source"] = os.path.basename(file_path)

#             pdf_docs.extend(loaded_docs)

#         except Exception as e:
#             print(f"Error loading PDF {file_path}: {e}")

#     # -----------------------------
#     # LOAD EXCEL
#     # -----------------------------

#     for file_path in excel_files:

#         try:
#             sheets = pd.read_excel(
#                 file_path,
#                 sheet_name=None,
#                 header=1,          # Header sebenarnya di baris kedua
#                 dtype=object
#             )

#             file_name = os.path.basename(file_path)

#             for sheet_name, df in sheets.items():

#                 df = df.dropna(how="all")
#                 df = df.dropna(axis=1, how="all")

#                 # Bersihkan nama kolom
#                 df.columns = [
#                     str(col).strip()
#                     for col in df.columns
#                 ]

#                 # Hilangkan spasi berlebih
#                 df.columns = [
#                     " ".join(col.split())
#                     for col in df.columns
#                 ]

#                 # Normalisasi nomor PO
#                 if "No PO" in df.columns:
#                     df["No PO"] = (
#                         df["No PO"]
#                         .astype("string")
#                         .str.replace(r"\.0$", "", regex=True)
#                         .str.strip()
#                     )

#                 # Konversi nilai uang
#                 money_columns = [
#                     "MATERIAL",
#                     "LABOUR",
#                     "TOTAL"
#                 ]

#                 for col in money_columns:

#                     if col in df.columns:

#                         df[col] = pd.to_numeric(
#                             df[col]
#                             .astype("string")
#                             .str.replace(".", "", regex=False)
#                             .str.replace(",", ".", regex=False)
#                             .str.replace(r"[^\d.-]", "", regex=True),
#                             errors="coerce"
#                         )

#                 dataset_key = f"{file_name} | {sheet_name}"

#                 excel_data[dataset_key] = df

#         except Exception as e:
#             print(f"Error loading Excel {file_path}: {e}")

#     return pdf_docs, excel_data, pdf_files, excel_files


# # =========================================================
# # 3. CONVERT EXCEL ROWS INTO RAG DOCUMENTS
# # =========================================================

# def excel_to_documents(excel_data):

#     documents = []

#     for dataset_key, df in excel_data.items():

#         file_name, sheet_name = dataset_key.split(" | ", 1)

#         for index, row in df.iterrows():

#             row_content = []

#             for column, value in row.items():

#                 if pd.notna(value):
#                     row_content.append(
#                         f"{column}: {value}"
#                     )

#             if not row_content:
#                 continue

#             content = (
#                 f"File Excel: {file_name}\n"
#                 f"Sheet: {sheet_name}\n"
#                 f"Baris Excel: {index + 2}\n"
#                 + "\n".join(row_content)
#             )

#             documents.append(
#                 Document(
#                     page_content=content,
#                     metadata={
#                         "source": file_name,
#                         "file_type": "Excel",
#                         "sheet": str(sheet_name),
#                         "row": int(index + 2)
#                     }
#                 )
#             )

#     return documents


# # =========================================================
# # 4. CREATE DOCUMENT CHUNKS
# # =========================================================

# def create_chunks(pdf_docs, excel_docs):

#     all_docs = pdf_docs + excel_docs

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=CHUNK_SIZE,
#         chunk_overlap=CHUNK_OVERLAP
#     )

#     chunks = splitter.split_documents(all_docs)

#     return chunks

# @st.cache_resource(show_spinner=False)
# def get_vectorstore():

#     embeddings = HuggingFaceEmbeddings(
#         model_name=EMBEDDING_MODEL,
#         model_kwargs={"device": "cpu"},
#         encode_kwargs={"normalize_embeddings": True}
#     )

#     vectorstore = Chroma(
#         collection_name=COLLECTION_NAME,
#         embedding_function=embeddings,
#         persist_directory=CHROMA_DIR
#     )

#     return vectorstore


# def create_document_id(doc):

#     content = (
#         json.dumps(
#             doc.metadata,
#             sort_keys=True,
#             ensure_ascii=False
#         )
#         + doc.page_content
#     )

#     return hashlib.sha256(
#         content.encode("utf-8")
#     ).hexdigest()


# def index_documents(vectorstore, chunks):

#     if not chunks:
#         return 0

#     existing_ids = set(
#         vectorstore.get()["ids"]
#     )

#     new_docs = []
#     new_ids = []

#     for doc in chunks:

#         doc_id = create_document_id(doc)

#         if doc_id not in existing_ids:

#             new_docs.append(doc)
#             new_ids.append(doc_id)

#             existing_ids.add(doc_id)

#     if new_docs:

#         vectorstore.add_documents(
#             documents=new_docs,
#             ids=new_ids
#         )

#     return len(new_docs)


# # =========================================================
# # 6. RAG RETRIEVAL
# # =========================================================

# def retrieve_documents(vectorstore, query, k=15):
    
#     retriever = vectorstore.as_retriever(
#     search_type="mmr",
#     search_kwargs={
#         "k": k,
#         "fetch_k": 60,
#         "lambda_mult": 0.7
#         }
#     )

#     results = retriever.invoke(query)

#     context = []

#     for doc in results:

#         metadata = doc.metadata

#         source = metadata.get("source", "Unknown")
#         file_type = metadata.get("file_type", "PDF")

#         if file_type == "Excel":

#             source_info = (
#                 f"File: {source} | "
#                 f"Sheet: {metadata.get('sheet')} | "
#                 f"Baris: {metadata.get('row')}"
#             )

#         else:

#             source_info = (
#                 f"File: {source} | "
#                 f"Halaman: {metadata.get('page', '-')}"
#             )

#         context.append(
#             f"{source_info}\n{doc.page_content}"
#         )

#     return "\n\n".join(context), results

# def get_unique_sources(sources):

#     unique_sources = []
#     seen = set()

#     for doc in sources:

#         metadata = doc.metadata

#         file_type = metadata.get("file_type", "PDF")
#         source = metadata.get("source", "Unknown")

#         if file_type == "Excel":

#             key = (
#                 "Excel",
#                 source,
#                 metadata.get("sheet"),
#                 metadata.get("row")
#             )

#         else:

#             key = (
#                 "PDF",
#                 source,
#                 metadata.get("page")
#             )

#         if key not in seen:

#             seen.add(key)
#             unique_sources.append(metadata)

#     return unique_sources

# # =========================================================
# # 4. CREATE ANALYSIS PLAN USING KONEKTIKA
# # =========================================================

# def create_analysis_plan(question, excel_data):

#     dataset_information = []

#     for dataset_key, df in excel_data.items():

#         sample = df.head(3).fillna("").astype(str)

#         dataset_information.append({
#             "dataset": dataset_key,
#             "columns": list(df.columns),
#             "sample_data": sample.to_dict(orient="records")
#         })

#     prompt = f"""
# Anda adalah asisten admin dan data analyst.

# Tentukan apakah pertanyaan pengguna membutuhkan:
# - excel: analisis menggunakan Pandas
# - document: pencarian dokumen menggunakan RAG
# - both: membutuhkan Excel dan dokumen

# Data Excel yang tersedia:
# {json.dumps(dataset_information, ensure_ascii=False, default=str)}

# Pertanyaan pengguna:
# {question}

# Buat rencana operasi Excel jika diperlukan.
# Jangan membuat kode Python.

# Gunakan JSON dengan format:

# {{
#     "source": "excel",
#     "dataset": "nama dataset yang dipilih",
#     "task": "sum",
#     "column": "nama kolom",
#     "group_by": [],
#     "filters": [],
#     "sort_by": null,
#     "ascending": false,
#     "top_n": 10
# }}

# Pilihan source:
# excel, document, both

# Pilihan task:
# sum, mean, count, count_rows, min, max,
# groupby_sum, groupby_mean, groupby_count,
# top_n, describe, list

# Operator filter:
# contains, equals, not_equals, gt, gte, lt, lte

# Aturan:
# 1. Gunakan dataset dan kolom yang tersedia.
# 2. Total nilai menggunakan sum.
# 3. Jumlah baris menggunakan count_rows.
# 4. Rekap kategori menggunakan groupby_sum atau groupby_count.
# 5. Nilai tertinggi menggunakan top_n.
# 6. Jika tidak berkaitan dengan Excel, gunakan document.
# 7. Jika membutuhkan Excel dan PDF, gunakan both.
# 8. Jangan mengarang nama kolom.
# 9. Keluarkan JSON valid saja.
# """

#     response = ask_konektika(
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ]
#     )

#     # Mengantisipasi JSON yang dibungkus markdown
#     response = response.strip()

#     response = re.sub(
#         r"^```(?:json)?\s*|\s*```$",
#         "",
#         response
#     )

#     return json.loads(response)


# # =========================================================
# # 8. VALIDATE AND EXECUTE PANDAS PLAN
# # =========================================================

# def analyze_excel(plan, excel_data):

#     dataset_key = plan.get("dataset")

#     if dataset_key not in excel_data:
#         return None, "Dataset Excel tidak ditemukan."

#     df = excel_data[dataset_key].copy()

#     # -----------------------------
#     # VALIDATE COLUMNS
#     # -----------------------------

#     valid_columns = list(df.columns)

#     def get_valid_column(column):

#         if column is None:
#             return None

#         for valid_column in valid_columns:

#             if str(valid_column).lower() == str(column).lower():
#                 return valid_column

#         raise ValueError(
#             f"Kolom '{column}' tidak ditemukan."
#         )

#     # -----------------------------
#     # APPLY FILTERS
#     # -----------------------------

#     for condition in plan.get("filters", []):

#         column = get_valid_column(
#             condition.get("column")
#         )

#         operator = condition.get("operator")
#         value = condition.get("value")

#         if operator not in [
#             "contains", "equals", "not_equals",
#             "gt", "gte", "lt", "lte"
#         ]:
#             raise ValueError("Operator filter tidak valid.")

#         series = df[column]

#         if operator == "contains":

#             mask = series.astype(str).str.contains(
#                 str(value),
#                 case=False,
#                 na=False,
#                 regex=False
#             )

#         elif operator == "equals":

#             mask = (
#                 series.astype(str).str.lower()
#                 == str(value).lower()
#             )

#         elif operator == "not_equals":

#             mask = (
#                 series.astype(str).str.lower()
#                 != str(value).lower()
#             )

#         else:

#             numeric_series = pd.to_numeric(
#                 series.astype(str).str.replace(",", "", regex=False),
#                 errors="coerce"
#             )

#             numeric_value = pd.to_numeric(
#                 str(value).replace(",", ""),
#                 errors="coerce"
#             )

#             if pd.isna(numeric_value):
#                 raise ValueError("Nilai filter numerik tidak valid.")

#             if operator == "gt":
#                 mask = numeric_series > numeric_value

#             elif operator == "gte":
#                 mask = numeric_series >= numeric_value

#             elif operator == "lt":
#                 mask = numeric_series < numeric_value

#             else:
#                 mask = numeric_series <= numeric_value

#         df = df[mask]

#     # -----------------------------
#     # EXECUTE TASK
#     # -----------------------------

#     task = plan.get("task")
#     column = get_valid_column(plan.get("column"))

#     if task == "count_rows":

#         result = pd.DataFrame({
#             "Keterangan": ["Jumlah baris"],
#             "Hasil": [len(df)]
#         })

#     elif task == "count":

#         if column is None:
#             raise ValueError("Kolom untuk count belum ditentukan.")

#         result = pd.DataFrame({
#             "Keterangan": [f"Jumlah data {column}"],
#             "Hasil": [df[column].count()]
#         })

#     elif task in ["sum", "mean", "min", "max"]:

#         if column is None:
#             raise ValueError("Kolom analisis belum ditentukan.")

#         numeric = pd.to_numeric(
#             df[column].astype(str).str.replace(",", "", regex=False),
#             errors="coerce"
#         )

#         if task == "sum":
#             value = numeric.sum()

#         elif task == "mean":
#             value = numeric.mean()

#         elif task == "min":
#             value = numeric.min()

#         else:
#             value = numeric.max()

#         result = pd.DataFrame({
#             "Keterangan": [f"{task.upper()} - {column}"],
#             "Hasil": [value]
#         })

#     elif task in [
#         "groupby_sum",
#         "groupby_mean",
#         "groupby_count"
#     ]:

#         group_columns = [
#             get_valid_column(c)
#             for c in plan.get("group_by", [])
#         ]

#         if not group_columns:
#             raise ValueError("Kolom pengelompokan belum ditentukan.")

#         if task == "groupby_count":

#             result = (
#                 df.groupby(group_columns, dropna=False)
#                 .size()
#                 .reset_index(name="Jumlah Data")
#             )

#         else:

#             if column is None:
#                 raise ValueError("Kolom nilai belum ditentukan.")

#             df[column] = pd.to_numeric(
#                 df[column].astype(str).str.replace(",", "", regex=False),
#                 errors="coerce"
#             )

#             if task == "groupby_sum":

#                 result = (
#                     df.groupby(group_columns, dropna=False)[column]
#                     .sum()
#                     .reset_index()
#                 )

#             else:

#                 result = (
#                     df.groupby(group_columns, dropna=False)[column]
#                     .mean()
#                     .reset_index()
#                 )

#     elif task == "top_n":

#         if column is None:
#             raise ValueError("Kolom ranking belum ditentukan.")

#         df[column] = pd.to_numeric(
#             df[column].astype(str).str.replace(",", "", regex=False),
#             errors="coerce"
#         )

#         result = df.sort_values(
#             by=column,
#             ascending=bool(plan.get("ascending", False))
#         ).head(
#             max(1, min(int(plan.get("top_n", 10)), 100))
#         )

#     elif task == "describe":

#         result = df.describe(
#             include="all"
#         ).reset_index()

#     elif task == "list":

#         result = df.head(100)

#     else:

#         raise ValueError(
#             f"Jenis analisis '{task}' belum didukung."
#         )

#     return result, None

# def generate_answer(question, context):

#     prompt = f"""
# Anda adalah ORBIT, asisten admin dokumen.

# Jawab pertanyaan berdasarkan konteks dokumen berikut.

# Aturan:
# - Gunakan bahasa Indonesia.
# - Jawab dengan jelas dan profesional.
# - Jangan mengarang informasi.
# - Jika informasi tidak ditemukan, katakan tidak ditemukan.
# - Sebutkan nama file dan halaman jika tersedia.

# Konteks:
# {context}

# Pertanyaan:
# {question}
# """

#     return stream_konektika(
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ]
#     )

#     return response.message.content

# def explain_excel_result(question, dataset_key, result):

#     result_text = result.to_string(index=False)

#     prompt = f"""
#     Anda adalah ORBIT, asisten admin dan data analyst.

#     Jelaskan hasil analisis Excel berikut dalam bahasa Indonesia.

#     Pertanyaan:
#     {question}

#     Sumber data:
#     {dataset_key}

#     Hasil perhitungan Pandas:
#     {result_text}

#     Aturan:
#     - Gunakan angka hasil perhitungan apa adanya.
#     - Jangan mengubah atau mengarang angka.
#     - Jelaskan kesimpulan secara singkat.
#     - Jika hasil berupa tabel, jelaskan poin pentingnya.
#     - Sebutkan bahwa hasil berasal dari file Excel.
#     """

#     return stream_konektika(
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ]
#     )

#     return response.message.content

# def normalize_po(value):
#     if pd.isna(value):
#         return ""

#     value = str(value).strip()
#     value = re.sub(r"\.0$", "", value)
#     value = re.sub(r"\D", "", value)

#     return value


# def search_po(po_number, excel_data):

#     target_po = normalize_po(po_number)
#     results = []

#     for dataset_key, df in excel_data.items():

#         if "No PO" not in df.columns:
#             continue

#         matched = df[
#             df["No PO"].apply(normalize_po) == target_po
#         ]

#         if not matched.empty:
#             result = matched.copy()
#             result["Source Excel"] = dataset_key
#             results.append(result)

#     if not results:
#         return None

#     return pd.concat(results, ignore_index=True)


# # =========================================================
# # 10. STREAMLIT INTERFACE
# # =========================================================

# st.title("🛰️ ORBIT AI AGENT")
# st.caption(
#     "Operational Records & Business Intelligence Technology - Asisten AI untuk pencarian & analisa"
# )

# with st.spinner("Membaca dokumen PDF"):

#     pdf_docs, excel_data, pdf_files, excel_files = load_all_data()

#     excel_docs = excel_to_documents(excel_data)

#     chunks = create_chunks(
#         pdf_docs,
#         excel_docs
#     )

#     vectorstore = get_vectorstore()

#     new_embeddings = index_documents(
#         vectorstore,
#         chunks
#     )

# # =========================================================
# # 11. SIDEBAR INFORMATION
# # =========================================================

# st.sidebar.header("📊 Document Information")

# st.sidebar.metric(
#     "Total PDF",
#     len(pdf_files)
# )

# st.sidebar.metric(
#     "Total Excel",
#     len(excel_files)
# )

# st.sidebar.metric(
#     "Total PDF Pages",
#     len(pdf_docs)
# )

# st.sidebar.metric(
#     "Total Excel Rows",
#     sum(len(df) for df in excel_data.values())
# )

# st.sidebar.metric(
#     "Total RAG Chunks",
#     len(chunks)
# )

# st.sidebar.metric(
#     "New Embeddings",
#     new_embeddings
# )

# # =========================================================
# # 12. CHAT INTERFACE
# # =========================================================

# if "messages" not in st.session_state:
#     st.session_state.messages = []

# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

#         if message.get("table") is not None:
#             st.dataframe(
#                 message["table"],
#                 use_container_width=True
#             )

# user_query = st.chat_input(
#     "Tanyakan ORBIT...."
# )

# if user_query:

#     st.session_state.messages.append({
#         "role": "user",
#         "content": user_query
#     })

#     with st.chat_message("user"):
#         st.markdown(user_query)

#     with st.chat_message("assistant"):

#         answer = ""
#         result_table = None
#         answer_displayed = False

#         try:
            
#             # =====================================
#             # DIRECT PO SEARCH USING PANDAS
#             # =====================================

#             po_match = re.search(
#                 r"\b\d{10}\b",
#                 user_query
#             )

#             if po_match:

#                 po_number = po_match.group(0)

#                 po_result = search_po(
#                     po_number,
#                     excel_data
#                 )

#                 if po_result is not None:

#                     st.markdown("### 📊 Hasil Pencarian PO")

#                     st.dataframe(
#                         po_result,
#                         use_container_width=True
#                     )

#                     total_value = po_result["TOTAL"].sum()

#                     answer = (
#                         f"PO **{po_number}** ditemukan.\n\n"
#                         f"**Total nilai PO: "
#                         f"Rp {total_value:,.0f}**"
#                     )

#                     st.success(answer)
                    
#                     answer_displayed = True

#                     st.session_state.messages.append({
#                         "role": "assistant",
#                         "content": answer
#                     })

#                 else:

#                     answer = f"PO {po_number} tidak ditemukan di Excel."

#                     st.warning(answer)

#                     answer_displayed = True

#                     st.session_state.messages.append({
#                         "role": "assistant",
#                         "content": answer
#                     })

#             else:

#                 if excel_data:

#                     with st.spinner("Memahami pertanyaan..."):

#                         plan = create_analysis_plan(
#                             user_query,
#                             excel_data
#                         )

#                     source_type = plan.get(
#                         "source",
#                         "document"
#                     )

#                 else:

#                     source_type = "document"
#                     plan = {}

#                 # -----------------------------
#                 # EXCEL ANALYSIS
#                 # -----------------------------

#                 if source_type in ["excel", "both"]:

#                     with st.spinner("Menganalisis data Excel dengan Pandas..."):

#                         result_table, error = analyze_excel(
#                             plan,
#                             excel_data
#                         )

#                     if error:

#                         answer = f"Analisis Excel gagal: {error}"

#                     else:

#                         # answer = explain_excel_result(
#                         #     user_query,
#                         #     plan.get("dataset"),
#                         #     result_table
#                         # )
#                         answer = st.write_stream(
#                             explain_excel_result(
#                                 user_query,
#                                 plan.get("dataset"),
#                                 result_table
#                             )
#                         )

#                         answer_displayed = True

#                         st.markdown("### 📊 Hasil Analisis Excel")

#                         st.dataframe(
#                             result_table,
#                             use_container_width=True
#                         )

#                         st.caption(
#                             f"Sumber: {plan.get('dataset')}"
#                         )

#                 # -----------------------------
#                 # PDF / RAG SEARCH
#                 # -----------------------------

#                 if source_type in ["document", "both"]:

#                     with st.spinner("Mencari informasi..."):

#                         context, sources = retrieve_documents(
#                             vectorstore,
#                             user_query,
#                             k=15
#                         )

#                         document_answer = st.write_stream(
#                             generate_answer(
#                                 user_query,
#                                 context
#                             )
#                         )

#                         answer_displayed = True

#                     if source_type == "both":

#                         answer += (
#                             "\n\n### 📄 Informasi dari Dokumen\n\n"
#                             + document_answer
#                         )

#                     else:

#                         answer = document_answer

#             if not answer_displayed and answer:

#                 st.markdown(answer)

#             # Simpan jawaban satu kali ke chat history
#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": answer,
#                 "table": (
#                     result_table.to_dict(orient="records")
#                     if result_table is not None
#                     else None
#                 )
#             })

#         except Exception as e:

#             error_message = f"Terjadi kesalahan: {str(e)}"

#             st.error(error_message)

#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": error_message
#             })


# NEW CODE FROM CLAUDE
import os
import re
import json
import hashlib

import numpy as np
import pandas as pd
import streamlit as st

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from openai import OpenAI

from landing import show_landing
from auth import show_login, logout

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(page_title="ORBIT", page_icon="📁", layout="wide")

DATA_DIR = "Data"
CHROMA_DIR = "chroma_db"

LLM_MODEL = "konektika-thinking"
KONEKTIKA_BASE_URL = "https://konektika.web.id/v1"

# Model multilingual: jauh lebih baik untuk bahasa Indonesia
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
# Nama collection mengikuti model, agar tidak bentrok dengan index lama
COLLECTION_NAME = "ORBIT_" + re.sub(r"\W+", "_", EMBEDDING_MODEL.split("/")[-1])

CHUNK_SIZE = 1000
RAG_K = 8   # jumlah chunk konteks (turunkan = token & biaya lebih kecil)
CHUNK_OVERLAP = 150
HEADER_SCAN_ROWS = 15

try:
    api_key = st.secrets["KONEKTIKA_API_KEY"]
except (KeyError, FileNotFoundError):
    api_key = os.getenv("KONEKTIKA_API_KEY")

if not api_key:
    st.error("KONEKTIKA_API_KEY belum dikonfigurasi.")
    st.stop()

client = OpenAI(api_key=api_key, base_url=KONEKTIKA_BASE_URL)


# =========================================================
# 2. LLM HELPERS
# =========================================================

def ask_konektika(messages, response_format=None):
    params = {"model": LLM_MODEL, "messages": messages, "stream": False}
    if response_format:
        params["response_format"] = response_format
    response = client.chat.completions.create(**params)
    return response.choices[0].message.content or ""


def stream_konektika(messages):
    response = client.chat.completions.create(
        model=LLM_MODEL, messages=messages, stream=True
    )
    for chunk in response:
        if not chunk.choices:
            continue
        content = chunk.choices[0].delta.content
        if content:
            yield content


# =========================================================
# 3. GENERAL HELPERS
# =========================================================

def norm_name(text):
    """Normalisasi nama kolom: 'No. PO' -> 'nopo'."""
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def find_column(df, candidates):
    wanted = {norm_name(c) for c in candidates}
    for col in df.columns:
        if norm_name(col) in wanted:
            return col
    return None


def parse_number(value):
    """Parse angka format Indonesia (1.500.000,50) maupun Inggris (1,500,000.50)."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)

    s = re.sub(r"[^\d,.\-]", "", str(value))
    if not s or s in {"-", ".", ","}:
        return np.nan

    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):      # 1.500.000,50
            s = s.replace(".", "").replace(",", ".")
        else:                                 # 1,500,000.50
            s = s.replace(",", "")
    elif "," in s:
        if re.fullmatch(r"-?\d+,\d{1,2}", s):  # 12,5
            s = s.replace(",", ".")
        else:                                  # 1,500,000
            s = s.replace(",", "")
    elif s.count(".") > 1 or re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")                 # 1.500.000

    try:
        return float(s)
    except ValueError:
        return np.nan


def to_number(series):
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    return series.map(parse_number)


def safe_df(df):
    """Hindari error Arrow pada kolom object bertipe campuran."""
    df = df.copy()
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].map(lambda v: "" if pd.isna(v) else str(v))
    return df


def show_df(df):
    st.dataframe(safe_df(df), width="stretch")


def format_value(value):
    if isinstance(value, (pd.Timestamp,)) or hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, (float, np.floating)) and float(value).is_integer():
        return str(int(value))
    return str(value)


COMBINED_NAME = "Gabungan Project (List + Periode + Schema)"


def add_combined_dataset(excel_data):
    """Gabungkan dataset yang punya kolom WBS agar pertanyaan lintas file bisa dijawab.

    Basis  = dataset WBS dengan baris terbanyak (mis. Periode Project).
    Lainnya digabung lewat WBS (+ AMD bila kedua sisi punya AMD dan WBS tidak unik),
    hanya kolom yang belum ada di basis yang ditambahkan.
    """
    wbs_sets = {k: df for k, df in excel_data.items() if find_column(df, ["WBS"]) is not None}
    if len(wbs_sets) < 2:
        return dict(excel_data)

    base_key = max(wbs_sets, key=lambda k: len(wbs_sets[k]))
    combined = wbs_sets[base_key].copy()
    base_wbs = find_column(combined, ["WBS"])

    for key, other in wbs_sets.items():
        if key == base_key:
            continue
        other_wbs = find_column(other, ["WBS"])
        other = other.rename(columns={other_wbs: base_wbs})

        new_cols = [c for c in other.columns if c not in combined.columns]
        if not new_cols:
            continue

        on = [base_wbs]
        amd_base, amd_other = find_column(combined, ["AMD"]), find_column(other, ["AMD"])
        if amd_base and amd_other and not other[base_wbs].is_unique:
            other = other.rename(columns={amd_other: amd_base})
            on.append(amd_base)
            combined[amd_base] = combined[amd_base].astype(str)
            other[amd_base] = other[amd_base].astype(str)

        right = other[on + new_cols].drop_duplicates(subset=on)
        combined = combined.merge(right, on=on, how="left")

    result = dict(excel_data)
    result[COMBINED_NAME] = combined
    return result


def make_unique(columns):
    seen, result = {}, []
    for col in columns:
        if col in seen:
            seen[col] += 1
            result.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            result.append(col)
    return result


# =========================================================
# 4. LOAD PDF & EXCEL
# =========================================================

def list_data_files():
    files = []
    if not os.path.exists(DATA_DIR):
        return files
    for root, _, names in os.walk(DATA_DIR):
        for name in names:
            if name.startswith("~$"):
                continue
            if name.lower().endswith((".pdf", ".xlsx", ".xls")):
                files.append(os.path.join(root, name))
    return sorted(files)


def get_files_signature():
    """Signature berubah jika file ditambah / diubah -> cache otomatis refresh."""
    return tuple(
        (f, os.path.getmtime(f), os.path.getsize(f)) for f in list_data_files()
    )


def detect_header_row(raw):
    """Cari baris header: baris pertama dengan jumlah sel terisi mendekati maksimum."""
    top = raw.head(HEADER_SCAN_ROWS)
    counts = top.notna().sum(axis=1)
    if counts.empty or counts.max() == 0:
        return None
    threshold = max(2, int(counts.max() * 0.6))
    for pos, cnt in enumerate(counts):
        if cnt >= threshold:
            return pos
    return int(counts.values.argmax())


def clean_excel_sheet(raw):
    header_pos = detect_header_row(raw)
    if header_pos is None:
        return None

    header = [
        " ".join(str(v).split()) if pd.notna(v) else ""
        for v in raw.iloc[header_pos]
    ]
    df = raw.iloc[header_pos + 1:].copy()   # index asli = nomor baris Excel - 1
    df.columns = header

    # buang kolom tanpa nama & kosong
    keep = [
        i for i, c in enumerate(df.columns)
        if c != "" or df.iloc[:, i].notna().any()
    ]
    df = df.iloc[:, keep]
    df.columns = make_unique(
        [c if c != "" else f"Kolom {i + 1}" for i, c in enumerate(df.columns)]
    )

    df = df.dropna(how="all").dropna(axis=1, how="all")

    # Kenali tipe asli: tanggal -> datetime, angka -> float/int
    df = df.infer_objects()

    # Kolom bertipe campuran (mis. AMD: 0, 'I', 'XVI', 'PK 2') -> teks seragam
    for col in df.columns:
        if df[col].dtype == object:
            values = df[col].dropna()
            kinds = {type(v) for v in values}
            if any(k is str for k in kinds) and len(kinds) > 1:
                df[col] = df[col].map(
                    lambda v: v if pd.isna(v)
                    else (str(int(v)) if isinstance(v, (int, float)) and float(v).is_integer() else str(v)).strip()
                )

    po_col = find_column(df, ["No PO", "Nomor PO", "PO Number", "PO"])
    if po_col is not None:
        df[po_col] = (
            df[po_col].astype("string")
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )

    for col in df.columns:
        if str(col).strip().upper() in {"MATERIAL", "LABOUR", "TOTAL"}:
            df[col] = to_number(df[col])

    return df


@st.cache_data(show_spinner=False)
def load_all_data(signature):
    pdf_docs, excel_data, report = [], {}, []
    pdf_files, excel_files = [], []

    for file_path in [item[0] for item in signature]:
        file_name = os.path.basename(file_path)

        # ---------------- PDF ----------------
        if file_path.lower().endswith(".pdf"):
            pdf_files.append(file_path)
            try:
                pages = PyPDFLoader(file_path).load()
                empty = 0
                for doc in pages:
                    doc.metadata["file_type"] = "PDF"
                    doc.metadata["source"] = file_name
                    if doc.page_content.strip():
                        pdf_docs.append(doc)
                    else:
                        empty += 1
                status = "OK" if not empty else f"OK ({empty} halaman tanpa teks / scan)"
                report.append({
                    "File": file_name, "Bagian": f"{len(pages)} halaman",
                    "Baris": "-", "Status": status
                })
            except Exception as e:
                report.append({
                    "File": file_name, "Bagian": "-", "Baris": "-",
                    "Status": f"GAGAL: {e}"
                })

        # ---------------- EXCEL ----------------
        else:
            excel_files.append(file_path)
            try:
                sheets = pd.read_excel(
                    file_path, sheet_name=None, header=None, dtype=object
                )
            except Exception as e:
                report.append({
                    "File": file_name, "Bagian": "-", "Baris": "-",
                    "Status": f"GAGAL: {e}"
                })
                continue

            for sheet_name, raw in sheets.items():
                try:
                    df = clean_excel_sheet(raw)
                    if df is None or df.empty:
                        report.append({
                            "File": file_name, "Bagian": str(sheet_name),
                            "Baris": 0, "Status": "Sheet kosong"
                        })
                        continue
                    excel_data[f"{file_name} | {sheet_name}"] = df
                    report.append({
                        "File": file_name, "Bagian": str(sheet_name),
                        "Baris": len(df), "Status": "OK"
                    })
                except Exception as e:
                    report.append({
                        "File": file_name, "Bagian": str(sheet_name),
                        "Baris": "-", "Status": f"GAGAL: {e}"
                    })

    return pdf_docs, excel_data, pdf_files, excel_files, report


# =========================================================
# 5. RAG: DOCUMENTS, CHUNKS, VECTORSTORE
# =========================================================

def excel_to_documents(excel_data):
    documents = []
    for dataset_key, df in excel_data.items():
        file_name, sheet_name = dataset_key.split(" | ", 1)

        for index, row in df.iterrows():
            parts = [
                f"{col}: {format_value(val)}"
                for col, val in row.items() if pd.notna(val)
            ]
            if not parts:
                continue

            excel_row = int(index) + 1   # index asli raw 0-based -> baris Excel
            content = (
                f"File Excel: {file_name}\n"
                f"Sheet: {sheet_name}\n"
                f"Baris Excel: {excel_row}\n" + "\n".join(parts)
            )
            documents.append(Document(
                page_content=content,
                metadata={
                    "source": file_name, "file_type": "Excel",
                    "sheet": str(sheet_name), "row": excel_row,
                },
            ))
    return documents


def create_chunks(pdf_docs, excel_docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    # Hanya PDF yang dipecah; satu baris Excel = satu dokumen utuh
    return splitter.split_documents(pdf_docs) + excel_docs


@st.cache_resource(show_spinner=False)
def get_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )


def create_document_id(doc):
    content = json.dumps(doc.metadata, sort_keys=True, ensure_ascii=False) + doc.page_content
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


@st.cache_resource(show_spinner="Mengindeks dokumen (hanya saat file berubah)...")
def sync_index(signature):
    pdf_docs, excel_data, *_ = load_all_data(signature)
    chunks = create_chunks(pdf_docs, excel_to_documents(excel_data))
    vs = get_vectorstore()

    wanted = {}
    for doc in chunks:
        wanted.setdefault(create_document_id(doc), doc)

    existing = set(vs.get(include=[])["ids"])

    stale = list(existing - set(wanted))
    for i in range(0, len(stale), 500):
        vs.delete(ids=stale[i:i + 500])

    new_ids = [i for i in wanted if i not in existing]
    for i in range(0, len(new_ids), 256):
        batch = new_ids[i:i + 256]
        vs.add_documents(documents=[wanted[b] for b in batch], ids=batch)

    return {"chunks": len(wanted), "new": len(new_ids), "removed": len(stale)}


def retrieve_documents(vectorstore, query, k=15):
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": k, "fetch_k": 60, "lambda_mult": 0.7},
    )
    results = retriever.invoke(query)

    context = []
    for doc in results:
        m = doc.metadata
        if m.get("file_type") == "Excel":
            info = f"File: {m.get('source')} | Sheet: {m.get('sheet')} | Baris: {m.get('row')}"
        else:
            page = m.get("page")
            page = page + 1 if isinstance(page, int) else "-"
            info = f"File: {m.get('source')} | Halaman: {page}"
        context.append(f"{info}\n{doc.page_content}")

    return "\n\n".join(context), results


def format_sources(docs):
    seen, lines = set(), []
    for doc in docs:
        m = doc.metadata
        if m.get("file_type") == "Excel":
            key = ("Excel", m.get("source"), m.get("sheet"), m.get("row"))
            text = f"📊 {m.get('source')} | Sheet {m.get('sheet')} | Baris {m.get('row')}"
        else:
            page = m.get("page")
            page = page + 1 if isinstance(page, int) else "-"
            key = ("PDF", m.get("source"), page)
            text = f"📄 {m.get('source')} | Halaman {page}"
        if key not in seen:
            seen.add(key)
            lines.append(f"- {text}")
    return "\n".join(lines)


# =========================================================
# 6. ANALYSIS PLAN (LLM -> JSON)
# =========================================================

def extract_json(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL)
    text = re.sub(r"```(?:json)?", "", text)
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("Respons LLM tidak berisi JSON.")
    return json.loads(match.group(0))


def create_analysis_plan(question, excel_data):
    dataset_information = []
    for dataset_key, df in excel_data.items():
        sample = df.head(2).fillna("").astype(str)
        dataset_information.append({
            "dataset": dataset_key,
            "columns": list(df.columns),
            "sample_data": sample.to_dict(orient="records"),
        })

    prompt = f"""
Anda adalah asisten admin dan data analyst.

Tentukan apakah pertanyaan pengguna membutuhkan:
- excel: analisis menggunakan Pandas
- document: pencarian dokumen menggunakan RAG
- both: membutuhkan Excel dan dokumen

Tanggal hari ini: {pd.Timestamp.today().strftime("%Y-%m-%d")}

Data Excel yang tersedia:
{json.dumps(dataset_information, ensure_ascii=False, default=str)}

Catatan relasi data:
- Dataset yang punya kolom WBS saling berelasi lewat WBS (satu WBS = satu project).
- Satu WBS bisa punya beberapa baris (amandemen/periode), jadi untuk menghitung
  jumlah PROJECT gunakan nunique / groupby_nunique pada kolom WBS, bukan count_rows.
- Jika pertanyaan membutuhkan kolom dari beberapa file sekaligus (mis. Region + periode
  kontrak + skema tarif), gunakan dataset "{COMBINED_NAME}".
- Kolom tanggal dapat difilter dengan operator gt/gte/lt/lte/equals, nilai format YYYY-MM-DD
  atau "today". Kontrak aktif = Start Period <= hari ini dan End Period >= hari ini.

Pertanyaan pengguna:
{question}

Buat rencana operasi Excel jika diperlukan. Jangan membuat kode Python.

Gunakan JSON dengan format:

{{
    "source": "excel",
    "dataset": "nama dataset yang dipilih",
    "task": "sum",
    "column": "nama kolom",
    "group_by": [],
    "filters": [{{"column": "nama kolom", "operator": "contains", "value": "teks"}}],
    "sort_by": null,
    "ascending": false,
    "top_n": 10
}}

Pilihan source: excel, document, both
Pilihan task: sum, mean, count, count_rows, min, max,
groupby_sum, groupby_mean, groupby_count, nunique, groupby_nunique,
top_n, describe, list
Operator filter: contains, equals, not_equals, gt, gte, lt, lte

Aturan:
1. Gunakan dataset dan kolom yang tersedia (nama persis seperti di data).
2. Total nilai menggunakan sum.
3. Jumlah baris menggunakan count_rows.
4. Rekap kategori menggunakan groupby_sum atau groupby_count.
5. Nilai tertinggi menggunakan top_n.
6. Jika tidak berkaitan dengan Excel, gunakan document.
7. Jika membutuhkan Excel dan PDF, gunakan both.
8. Jangan mengarang nama kolom.
9. Keluarkan JSON valid saja.
"""
    messages = [{"role": "user", "content": prompt}]

    raw = ask_konektika(messages)   # SATU panggilan LLM, tanpa retry

    return extract_json(raw)


@st.cache_data(show_spinner=False, ttl=3600)
def cached_plan(question, signature):
    """Pertanyaan yang sama + data yang sama -> tidak memanggil LLM lagi."""
    data = add_combined_dataset(load_all_data(signature)[1])
    return create_analysis_plan(question.strip(), data)


def resolve_dataset(plan, excel_data):
    name = plan.get("dataset")
    if name in excel_data:
        return name
    if name:
        for key in excel_data:
            if str(name).lower() in key.lower() or key.lower() in str(name).lower():
                return key
    if len(excel_data) == 1:
        return next(iter(excel_data))
    return None


# =========================================================
# 7. EXECUTE PANDAS PLAN
# =========================================================

def analyze_excel(plan, excel_data):
    dataset_key = resolve_dataset(plan, excel_data)
    if dataset_key is None:
        return None, None, "Dataset Excel tidak ditemukan."

    df = excel_data[dataset_key].copy()

    def get_valid_column(column):
        if column is None:
            return None
        for valid in df.columns:
            if str(valid).lower() == str(column).lower() or norm_name(valid) == norm_name(column):
                return valid
        raise ValueError(f"Kolom '{column}' tidak ditemukan.")

    # ---------- FILTERS ----------
    for cond in plan.get("filters") or []:
        column = get_valid_column(cond.get("column"))
        operator = cond.get("operator")
        value = cond.get("value")

        if operator not in {"contains", "equals", "not_equals", "gt", "gte", "lt", "lte"}:
            raise ValueError("Operator filter tidak valid.")

        series = df[column]

        if pd.api.types.is_datetime64_any_dtype(series) and operator in {
            "equals", "not_equals", "gt", "gte", "lt", "lte"
        }:
            target = (
                pd.Timestamp.today().normalize()
                if str(value).strip().lower() in {"today", "hari ini", "sekarang"}
                else pd.to_datetime(str(value), errors="coerce")
            )
            if pd.isna(target):
                raise ValueError(f"Nilai tanggal '{value}' tidak valid.")
            mask = {
                "equals": series == target,
                "not_equals": series != target,
                "gt": series > target,
                "gte": series >= target,
                "lt": series < target,
                "lte": series <= target,
            }[operator]
            df = df[mask.fillna(False)]
            continue

        if operator == "contains":
            mask = series.astype(str).str.contains(str(value), case=False, na=False, regex=False)
        elif operator == "equals":
            mask = series.astype(str).str.lower() == str(value).lower()
        elif operator == "not_equals":
            mask = series.astype(str).str.lower() != str(value).lower()
        else:
            numeric_series = to_number(series)
            numeric_value = parse_number(value)
            if pd.isna(numeric_value):
                raise ValueError("Nilai filter numerik tidak valid.")
            mask = {
                "gt": numeric_series > numeric_value,
                "gte": numeric_series >= numeric_value,
                "lt": numeric_series < numeric_value,
                "lte": numeric_series <= numeric_value,
            }[operator]

        df = df[mask.fillna(False)]

    # ---------- TASK ----------
    task = plan.get("task")
    column = get_valid_column(plan.get("column"))

    if task == "count_rows":
        result = pd.DataFrame({"Keterangan": ["Jumlah baris"], "Hasil": [len(df)]})

    elif task == "count":
        if column is None:
            raise ValueError("Kolom untuk count belum ditentukan.")
        result = pd.DataFrame({
            "Keterangan": [f"Jumlah data {column}"], "Hasil": [int(df[column].count())]
        })

    elif task == "nunique":
        if column is None:
            raise ValueError("Kolom untuk nunique belum ditentukan.")
        result = pd.DataFrame({
            "Keterangan": [f"Jumlah unik {column}"], "Hasil": [int(df[column].nunique())]
        })

    elif task == "groupby_nunique":
        group_columns = [get_valid_column(c) for c in plan.get("group_by") or []]
        if not group_columns or column is None:
            raise ValueError("Kolom pengelompokan/nilai belum ditentukan.")
        result = (
            df.groupby(group_columns, dropna=False)[column]
            .nunique().reset_index(name=f"Jumlah unik {column}")
        )

    elif task in {"sum", "mean", "min", "max"}:
        if column is None:
            raise ValueError("Kolom analisis belum ditentukan.")
        numeric = (
            df[column] if pd.api.types.is_datetime64_any_dtype(df[column]) else to_number(df[column])
        )
        value = getattr(numeric, task)()
        result = pd.DataFrame({
            "Keterangan": [f"{task.upper()} - {column}"], "Hasil": [value]
        })

    elif task in {"groupby_sum", "groupby_mean", "groupby_count"}:
        group_columns = [get_valid_column(c) for c in plan.get("group_by") or []]
        if not group_columns:
            raise ValueError("Kolom pengelompokan belum ditentukan.")

        if task == "groupby_count":
            result = df.groupby(group_columns, dropna=False).size().reset_index(name="Jumlah Data")
        else:
            if column is None:
                raise ValueError("Kolom nilai belum ditentukan.")
            df[column] = to_number(df[column])
            grouped = df.groupby(group_columns, dropna=False)[column]
            result = (grouped.sum() if task == "groupby_sum" else grouped.mean()).reset_index()

    elif task == "top_n":
        if column is None:
            raise ValueError("Kolom ranking belum ditentukan.")
        df[column] = to_number(df[column])
        try:
            top_n = max(1, min(int(plan.get("top_n") or 10), 100))
        except (TypeError, ValueError):
            top_n = 10
        result = df.sort_values(
            by=column, ascending=bool(plan.get("ascending", False))
        ).head(top_n)

    elif task == "describe":
        result = df.describe(include="all").reset_index()

    elif task == "list":
        result = df.head(100)

    else:
        raise ValueError(f"Jenis analisis '{task}' belum didukung.")

    return result, dataset_key, None


# =========================================================
# 8. ANSWER GENERATION
# =========================================================

def generate_answer(question, context):
    prompt = f"""
Anda adalah ORBIT, asisten admin dokumen.

Jawab pertanyaan berdasarkan konteks dokumen berikut.

Aturan:
- Gunakan bahasa Indonesia.
- Jawab dengan jelas dan profesional.
- Jangan mengarang informasi.
- Jika informasi tidak ditemukan, katakan tidak ditemukan.
- Sebutkan nama file dan halaman jika tersedia.

Konteks:
{context}

Pertanyaan:
{question}
"""
    return stream_konektika([{"role": "user", "content": prompt}])


def summarize_excel_result(dataset_key, result):
    """Ringkasan deterministik (tanpa LLM, 0 kredit)."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return f"{v:,.2f}".rstrip("0").rstrip(".")
        if isinstance(v, (int, np.integer)):
            return f"{v:,}"
        return str(v)

    if {"Keterangan", "Hasil"} <= set(result.columns) and len(result) == 1:
        text = f"**{result.iloc[0]['Keterangan']}: {fmt(result.iloc[0]['Hasil'])}**"
    else:
        text = f"Ditemukan **{len(result)} baris** hasil analisis."
    return text + f"\n\n_Sumber: {dataset_key}_"

def summarize_excel_result_ai(question, dataset_key, result):
    """
    AI membaca hasil analisis Pandas dan membuat interpretasi.
    Data asli tetap dihitung oleh Pandas.
    """

    # Maksimal 100 baris dikirim ke AI
    preview = result.head(100)

    data_text = preview.to_string(index=False)

    truncated = len(result) > len(preview)

    prompt = f"""
    Anda adalah ORBIT, Senior Data Analyst dan Business Intelligence Assistant.

    Tugas Anda adalah menjelaskan hasil analisis Excel yang telah dihitung
    oleh Pandas.

    Pertanyaan pengguna:
    {question}

    Dataset:
    {dataset_key}

    Jumlah baris hasil analisis:
    {len(result)}

    Kolom:
    {list(result.columns)}

    Data hasil analisis:
    {data_text}

    Aturan:
    1. Gunakan bahasa Indonesia profesional.
    2. Berikan ringkasan yang langsung menjawab pertanyaan.
    3. Jelaskan temuan penting dari data.
    4. Berikan insight apabila memang didukung data.
    5. Jangan mengarang angka atau informasi.
    6. Jangan menghitung ulang atau mengubah hasil Pandas.
    7. Jika data yang diberikan hanya sebagian, jelaskan keterbatasannya.
    8. Hindari pengulangan seluruh isi tabel.
    9. Akhiri dengan kesimpulan singkat.
    10. Gunakan Markdown agar mudah dibaca.

    Buat jawaban yang informatif, ringkas, dan profesional.
    """

    return ask_konektika([
            {"role": "user", "content": prompt}
        ])

# =========================================================
# 9. PO SEARCH
# =========================================================

def search_po(po_number, excel_data):
    target = re.sub(r"\D", "", str(po_number))
    results = []

    for dataset_key, df in excel_data.items():
        po_col = find_column(df, ["No PO", "Nomor PO", "PO Number", "PO"])
        if po_col is None:
            continue

        normalized = (
            df[po_col].astype("string")
            .str.replace(r"\.0$", "", regex=True)
            .str.replace(r"\D", "", regex=True)
        )
        matched = df[normalized == target]

        if not matched.empty:
            matched = matched.copy()
            matched["Source Excel"] = dataset_key
            results.append(matched)

    if not results:
        return None
    return pd.concat(results, ignore_index=True)


# =========================================================
# 10. LOAD DATA & INDEX
# =========================================================

# ---------- LANDING PAGE ----------
def warm_up():
    """Muat data, index, dan model embedding selagi pengguna membaca landing page.
    Hasilnya masuk cache, sehingga setelah klik Mulai aplikasi langsung tampil."""
    try:
        sig = get_files_signature()
        load_all_data(sig)
        sync_index(sig)
        get_vectorstore()
    except Exception:
        pass   # kegagalan akan ditampilkan saat aplikasi utama berjalan


def stop_with_warm_up():
    with st.spinner("⏳ Menyiapkan ORBIT di latar belakang..."):
        warm_up()
    st.stop()


# Alur: Landing Page -> Login -> App ORBIT
if not st.session_state.get("started", False):
    show_landing()
    stop_with_warm_up()

if not st.session_state.get("authenticated", False):
    show_login()
    stop_with_warm_up()

st.title("🛰️ ORBIT AI AGENT")
st.caption(
    "Operational Records & Business Intelligence Technology - Asisten AI untuk pencarian & analisa"
)

signature = get_files_signature()

with st.spinner("Membaca dokumen PDF & Excel..."):
    pdf_docs, excel_data, pdf_files, excel_files, load_report = load_all_data(signature)

analysis_data = add_combined_dataset(excel_data)   # raw + gabungan (untuk Pandas)
index_info = sync_index(signature)
vectorstore = get_vectorstore()

# =========================================================
# 11. SIDEBAR
# =========================================================

st.sidebar.markdown(f"👤 **{st.session_state.get('username', '')}**")

if st.sidebar.button("🚪 Logout", width="stretch"):
    logout()
    st.rerun()

if st.sidebar.button("🏠 Kembali ke Beranda", width="stretch"):
    logout()
    st.session_state.started = False
    st.rerun()

st.sidebar.header("📊 Document Information")
st.sidebar.metric("Total PDF", len(pdf_files))
st.sidebar.metric("Total Excel", len(excel_files))
st.sidebar.metric("Total PDF Pages (berisi teks)", len(pdf_docs))
st.sidebar.metric("Total Excel Rows", sum(len(df) for df in excel_data.values()))
st.sidebar.metric("Total RAG Chunks", index_info["chunks"])


with st.sidebar.expander("📋 Laporan Pembacaan File", expanded=False):
    if load_report:
        st.dataframe(pd.DataFrame(load_report).astype(str), width="stretch")
    else:
        st.write(f"Tidak ada file di folder '{DATA_DIR}'.")

# =========================================================
# 12. CHAT
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("table"):
            show_df(pd.DataFrame(message["table"]))
        if message.get("sources"):
            with st.expander("Sumber dokumen"):
                st.markdown(message["sources"])

user_query = st.chat_input("Tanyakan ORBIT....")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        answer, result_table, sources_text = "", None, ""
        status = st.status("🔎 Memahami pertanyaan...", expanded=False)

        try:
            handled = False

            # ---------- DIRECT PO SEARCH ----------
            po_match = re.search(r"(?<!\d)\d{10}(?!\d)", user_query)

            if po_match and excel_data:
                status.update(label="🔎 Mencari nomor PO di data Excel...")
                po_number = po_match.group(0)
                po_result = search_po(po_number, excel_data)

                if po_result is not None:
                    st.markdown("### 📊 Hasil Pencarian PO")
                    show_df(po_result)

                    total_col = find_column(po_result, ["TOTAL"])
                    answer = f"PO **{po_number}** ditemukan ({len(po_result)} baris)."
                    if total_col is not None:
                        total_value = po_result[total_col].sum()
                        answer += f"\n\n**Total nilai PO: Rp {total_value:,.0f}**"
                    st.success(answer)

                    result_table = po_result
                    handled = True
                # jika tidak ada di Excel -> lanjut ke pencarian dokumen (PDF)

            # ---------- PLAN ----------
            if not handled:
                plan, source_type = {}, "document"

                if excel_data:
                    try:
                        status.update(label="🔎 Memahami pertanyaan...")
                        plan = cached_plan(user_query, signature)
                        source_type = plan.get("source", "document")
                        if source_type not in {"excel", "document", "both"}:
                            source_type = "document"
                    except Exception as e:
                        st.caption(f"⚠️ Rencana analisis gagal ({e}); memakai pencarian dokumen.")
                        plan, source_type = {}, "document"

                # ---------- EXCEL ----------
                run_document = source_type in {"document", "both"}

                if source_type in {"excel", "both"}:
                    status.update(label="📊 Menganalisis data Excel dengan Pandas...")
                    try:
                        result_table, dataset_used, error = analyze_excel(plan, analysis_data)
                    except Exception as e:
                        result_table, dataset_used, error = None, None, str(e)

                    if error:
                        st.caption(f"⚠️ Analisis Excel gagal: {error}")
                        run_document = True      # fallback ke dokumen
                        result_table = None
                    else:
                        answer = summarize_excel_result_ai(
                                    user_query,
                                    dataset_used,
                                    result_table
                                )
                        st.markdown(answer)
                        st.markdown("### 📊 Hasil Analisis Excel")
                        show_df(result_table)

                # ---------- DOCUMENT / RAG ----------
                if run_document:
                    status.update(label="📄 Mencari informasi di dokumen PDF & Excel...")
                    context, source_docs = retrieve_documents(vectorstore, user_query, k=RAG_K)

                    if answer:
                        st.markdown("### 📄 Informasi dari Dokumen")

                    status.update(label="✍️ Menyusun jawaban dari dokumen (mohon tunggu)...")
                    document_answer = st.write_stream(generate_answer(user_query, context))
                    sources_text = format_sources(source_docs)

                    if sources_text:
                        with st.expander("Sumber dokumen"):
                            st.markdown(sources_text)

                    if answer:
                        answer += "\n\n### 📄 Informasi dari Dokumen\n\n" + document_answer
                    else:
                        answer = document_answer

            status.update(label="✅ Selesai", state="complete", expanded=False)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "table": (
                    safe_df(result_table).head(200).to_dict(orient="records")
                    if result_table is not None else None
                ),
                "sources": sources_text,
            })

        except Exception as e:
            error_message = f"Terjadi kesalahan: {e}"
            status.update(label="❌ Terjadi kesalahan", state="error", expanded=False)
            st.error(error_message)
            st.session_state.messages.append({
                "role": "assistant", "content": error_message
            })