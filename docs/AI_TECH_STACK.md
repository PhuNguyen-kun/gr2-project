# AI Tech Stack cho IELTS Writing Scoring

Phân tích output từ EXAMPLE.md và đề xuất công nghệ AI cụ thể để đạt được kết quả tương tự.

---

## 📊 Phân tích Output từ EXAMPLE.md

Output cần có các thành phần sau:

1. ✅ **Grammar Error Detection** - Phát hiện lỗi ngữ pháp
2. ✅ **Overall Band Score** - Điểm tổng thể (0-9)
3. ✅ **4 Tiêu chí với điểm số và sub-scores**:
   - Task Response (TR) với 6 sub-scores
   - Coherence & Cohesion (CC) với 5 sub-scores
   - Grammatical Range & Accuracy (GRA) với 3 sub-scores
   - Lexical Resource (LR) với 3 sub-scores
4. ✅ **Feedback chi tiết từng đoạn văn** - Comments + Rewrite suggestions
5. ✅ **Tips và cấu trúc** - Loại bài, mẹo hay, cấu trúc đề xuất
6. ✅ **Từ vựng liên quan** - Bảng từ vựng với định nghĩa
7. ✅ **Cấu trúc ngữ pháp** - Bảng các cấu trúc với ví dụ
8. ✅ **Bài luận mẫu** - Ở các band khác nhau

---

## 🛠️ Tech Stack đề xuất theo từng component

### 1. Grammar Error Detection

**Yêu cầu**: Phát hiện lỗi ngữ pháp và chính tả

**Tech Stack:**

#### **Option 1: LanguageTool (Recommend cho MVP)**
```python
import language_tool_python

tool = language_tool_python.LanguageTool('en-US')
matches = tool.check(essay_text)

# Phân loại lỗi
grammar_errors = [m for m in matches if m.category != 'TYPOS']
spelling_errors = [m for m in matches if m.category == 'TYPOS']
```

**Ưu điểm:**
- ✅ Free, open-source
- ✅ Nhanh, dễ sử dụng
- ✅ Phát hiện nhiều loại lỗi
- ✅ Có suggestions để sửa

**Nhược điểm:**
- ❌ Có thể miss một số lỗi phức tạp
- ❌ Không phải AI-based (rule-based)

#### **Option 2: Grammarly API (Nếu có budget)**
- ✅ Chính xác hơn
- ❌ Tốn phí
- ❌ Cần API key

#### **Option 3: spaCy + Custom Rules**
- ✅ Tùy chỉnh được
- ❌ Cần implement nhiều rules

**👉 Recommendation: LanguageTool cho MVP**

---

### 2. Overall Band Score & 4 Tiêu chí Scoring

**Yêu cầu**: Chấm điểm 4 tiêu chí + overall band score

**Tech Stack:**

#### **A. Feature Extraction**

**1. spaCy (NLP Processing)**
```python
import spacy

nlp = spacy.load("en_core_web_sm")
doc = nlp(essay_text)

# Extract features:
# - Word count, sentence count
# - POS tags, dependency parsing
# - Named entities
# - Sentence segmentation
```

**2. TextStat (Text Metrics)**
```python
import textstat

word_count = textstat.lexicon_count(essay_text)
sentence_count = textstat.sentence_count(essay_text)
avg_sentence_length = textstat.avg_sentence_length(essay_text)
flesch_score = textstat.flesch_reading_ease(essay_text)
```

**3. Custom Feature Extractors**
- Linking words detection
- Paragraph structure analysis
- Vocabulary diversity (type-token ratio)
- Advanced vocabulary detection

#### **B. Scoring Models**

**Option 1: Rule-based Scoring (Fallback/Support)**
```python
def score_tr_rule_based(features):
    score = 5.0
    if features['word_count'] >= 250:
        score += 0.5
    if features['topic_relevance'] > 0.7:
        score += 1.0
    # ... more rules
    return min(score, 9.0)
```

**Option 2: Fine-tuned Model (MVP - Primary)**

**a) Fine-tuned BERT/RoBERTa (Recommend)**
```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# Load fine-tuned model
model = AutoModelForSequenceClassification.from_pretrained(
    "./models/ielts-scorer-bert"
)
tokenizer = AutoTokenizer.from_pretrained("./models/ielts-scorer-bert")

# Predict band score
inputs = tokenizer(essay_text, return_tensors="pt", truncation=True, max_length=512)
outputs = model(**inputs)
band_score = outputs.logits.item()
```

**Tech Stack:**
- **HuggingFace Transformers**: `transformers` library
- **Pre-trained models**: `bert-base-uncased` hoặc `roberta-base`
- **Fine-tuning**: Train trên dataset IELTS essays với band scores

**b) scikit-learn (Traditional ML)**
```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge

# Train model với features đã extract
model = RandomForestRegressor(n_estimators=100)
model.fit(X_features, y_band_scores)

# Predict
band_score = model.predict([features])
```

**Tech Stack:**
- **scikit-learn**: Traditional ML models
- **XGBoost**: Gradient boosting (optional, tốt hơn RandomForest)

**Option 3: Hybrid (Best - Recommend cho MVP)**
```python
# Combine rule-based + Fine-tuned ML
rule_score = score_rule_based(features)
ml_score = fine_tuned_model.predict(essay_text)[0]
final_score = (rule_score * 0.3 + ml_score * 0.7)  # Weighted average

# Hoặc ensemble nhiều models
ensemble_score = (
    rule_score * 0.2 +
    fine_tuned_bert.predict(essay_text)[0] * 0.5 +
    fine_tuned_roberta.predict(essay_text)[0] * 0.3
)
```

**👉 Recommendation:**
- **MVP**: **Fine-tuned BERT/RoBERTa + Hybrid với rule-based**
- **Fallback**: Rule-based nếu model chưa train xong
- **Nâng cấp**: Ensemble nhiều models

---

### 3. Sub-scores cho từng Aspect

**Yêu cầu**: Tính điểm cho từng sub-aspect (ví dụ: Relevance, Clarity, Depth...)

**Tech Stack:**

#### **A. Task Response Sub-scores**

```python
def calculate_tr_sub_scores(essay_text, topic_text):
    """
    Tính sub-scores cho TR:
    - Relevance to Prompt
    - Clarity of Position
    - Depth of Ideas
    - Appropriateness of Format
    - Relevant & Specific Examples
    - Appropriate Word Count
    """
    sub_scores = {}
    
    # Relevance: Keyword matching với topic
    topic_keywords = extract_keywords(topic_text)
    essay_keywords = extract_keywords(essay_text)
    overlap = len(set(topic_keywords) & set(essay_keywords))
    sub_scores['relevance'] = min(9.0, 5.0 + (overlap / len(topic_keywords)) * 4)
    
    # Clarity: Detect position statement
    has_position = detect_position_statement(essay_text)
    sub_scores['clarity'] = 8.0 if has_position else 6.0
    
    # Depth: Analyze argument depth (sentence complexity, detail level)
    depth_score = analyze_argument_depth(essay_text)
    sub_scores['depth'] = depth_score
    
    # Format: Check essay structure (intro, body, conclusion)
    format_score = check_essay_format(essay_text)
    sub_scores['format'] = format_score
    
    # Examples: Detect và evaluate examples
    examples_score = evaluate_examples(essay_text)
    sub_scores['examples'] = examples_score
    
    # Word Count: Check if >= 250
    word_count = len(essay_text.split())
    sub_scores['word_count'] = 9.0 if word_count >= 250 else max(5.0, word_count / 250 * 9)
    
    return sub_scores
```

**Tech Stack:**
- **spaCy**: Keyword extraction, sentence analysis
- **NLTK**: Text analysis (optional)
- **Custom logic**: Rule-based scoring cho từng aspect

#### **B. Coherence & Cohesion Sub-scores**

```python
def calculate_cc_sub_scores(doc, sentences):
    """
    Tính sub-scores cho CC:
    - Logical Organization
    - Effective Introduction & Conclusion
    - Supported Main Points
    - Cohesive Devices Usage
    - Paragraphing
    """
    sub_scores = {}
    
    # Logical Organization: Paragraph structure analysis
    paragraph_structure = analyze_paragraph_structure(essay_text)
    sub_scores['logical_organization'] = evaluate_structure(paragraph_structure)
    
    # Introduction & Conclusion: Detect và evaluate
    intro_score = evaluate_introduction(essay_text)
    conclusion_score = evaluate_conclusion(essay_text)
    sub_scores['intro_conclusion'] = (intro_score + conclusion_score) / 2
    
    # Supported Main Points: Analyze argument support
    support_score = analyze_argument_support(doc)
    sub_scores['supported_points'] = support_score
    
    # Cohesive Devices: Count linking words
    linking_words = count_linking_words(doc)
    sub_scores['cohesive_devices'] = min(9.0, 5.0 + linking_words * 0.5)
    
    # Paragraphing: Evaluate paragraph structure
    paragraph_score = evaluate_paragraphing(essay_text)
    sub_scores['paragraphing'] = paragraph_score
    
    return sub_scores
```

**Tech Stack:**
- **spaCy**: Dependency parsing, sentence analysis
- **Regex**: Pattern matching cho linking words
- **Custom logic**: Paragraph structure analysis

---

### 4. Feedback Generation (Comments + Rewrite Suggestions)

**Yêu cầu**: Sinh feedback chi tiết cho từng đoạn văn + gợi ý rewrite

**Tech Stack:**

#### **Option 1: Template-based (MVP)**

```python
def generate_feedback_template_based(paragraph, scores, errors):
    """
    Generate feedback dựa trên templates
    """
    feedback = {
        'comments': [],
        'rewrite_suggestion': None
    }
    
    # Comments dựa trên scores và errors
    if scores['tr'] < 7.0:
        feedback['comments'].append(
            "Your essay doesn't fully address the topic. Try to include more relevant examples."
        )
    
    if errors['grammar_count'] > 5:
        feedback['comments'].append(
            f"You have {errors['grammar_count']} grammar errors. Review your grammar carefully."
        )
    
    # Rewrite suggestion dựa trên errors
    if errors['grammar_errors']:
        feedback['rewrite_suggestion'] = apply_grammar_fixes(paragraph, errors['grammar_errors'])
    
    return feedback
```

**Tech Stack:**
- **Jinja2**: Template engine (optional)
- **Custom templates**: Pre-defined feedback templates
- **LanguageTool**: Grammar fixes suggestions

#### **Option 2: RAG với Gemini API (Recommend cho MVP)**

```python
import google.generativeai as genai
from langchain.embeddings import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.llms import GoogleGenerativeAI

# Setup Gemini API
genai.configure(api_key="YOUR_GEMINI_API_KEY")

# Knowledge base: IELTS Writing guidelines, sample feedbacks
knowledge_base = [
    "Task Response requires addressing all parts of the question...",
    "Band 7.0 essays typically have clear position statements...",
    "Coherence & Cohesion involves using linking words effectively...",
    # ... more guidelines từ official IELTS band descriptors
]

# Setup RAG với Gemini
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
vectorstore = FAISS.from_texts(knowledge_base, embeddings)

llm = GoogleGenerativeAI(model="gemini-pro", temperature=0.7)

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3})
)

# Generate feedback
query = f"""
Provide detailed feedback for this IELTS essay paragraph:
{paragraph}

Band scores:
- Task Response: {scores['tr']}
- Coherence & Cohesion: {scores['cc']}
- Lexical Resource: {scores['lr']}
- Grammatical Range & Accuracy: {scores['gra']}

Errors found: {errors}

Provide:
1. Comments on strengths and weaknesses
2. Specific suggestions for improvement
3. A rewritten version of the paragraph
"""

feedback = qa_chain.run(query)
```

**Tech Stack:**
- **LangChain**: RAG framework
- **Google Gemini API**: `gemini-pro` cho generation
- **Google Generative AI Embeddings**: `models/embedding-001` cho retrieval
- **FAISS**: Vector store cho retrieval

**Setup:**
```bash
pip install langchain google-generativeai faiss-cpu
```

**👉 Recommendation:**
- **MVP**: RAG với Gemini API (đã có key)
- **Fallback**: Template-based nếu RAG fail hoặc rate limit

---

### 5. Tips và Cấu trúc (Loại bài, Mẹo hay)

**Yêu cầu**: Phân loại loại bài và đưa ra tips phù hợp

**Tech Stack:**

```python
def classify_essay_type(topic_text):
    """
    Phân loại loại bài: Opinion, Discussion, Problem-Solution, etc.
    """
    # Rule-based classification
    if "agree or disagree" in topic_text.lower():
        return "opinion"
    elif "discuss both views" in topic_text.lower():
        return "discussion"
    elif "problem" in topic_text.lower() and "solution" in topic_text.lower():
        return "problem_solution"
    # ... more patterns
    
    # Hoặc dùng ML classifier
    # model.predict([topic_text])
```

**Tech Stack:**
- **Rule-based**: Pattern matching với keywords
- **ML Classifier**: Fine-tuned BERT cho classification (optional)

```python
def get_tips_for_essay_type(essay_type):
    """
    Lấy tips dựa trên loại bài
    """
    tips_database = {
        "opinion": [
            "Nêu rõ quan điểm ngay từ đầu",
            "Đưa ra các luận điểm rõ ràng và có dẫn chứng",
            # ... more tips
        ],
        "discussion": [
            "Thảo luận cả hai quan điểm",
            "Đưa ra ý kiến cá nhân ở cuối",
            # ... more tips
        ]
    }
    return tips_database.get(essay_type, [])
```

**Tech Stack:**
- **Knowledge base**: Pre-defined tips database
- **JSON/YAML**: Lưu trữ tips

---

### 6. Từ vựng Liên quan

**Yêu cầu**: Extract và định nghĩa từ vựng quan trọng trong bài

**Tech Stack:**

```python
def extract_vocabulary(essay_text):
    """
    Extract từ vựng quan trọng từ essay
    """
    doc = nlp(essay_text)
    
    # Extract advanced vocabulary (nouns, adjectives, verbs)
    important_words = []
    for token in doc:
        if token.pos_ in ['NOUN', 'ADJ', 'VERB']:
            if not token.is_stop and len(token.text) > 5:  # Advanced words
                important_words.append({
                    'word': token.text,
                    'pos': token.pos_,
                    'definition': get_definition(token.text)  # Từ dictionary API
                })
    
    return important_words
```

**Tech Stack:**
- **spaCy**: POS tagging để filter từ vựng
- **Dictionary API**: 
  - **Free**: `py dictionary` library
  - **API**: WordsAPI, Oxford Dictionary API
- **WordNet**: NLTK WordNet cho definitions

```python
from nltk.corpus import wordnet

def get_definition(word):
    synsets = wordnet.synsets(word)
    if synsets:
        return synsets[0].definition()
    return None
```

---

### 7. Cấu trúc Ngữ pháp

**Yêu cầu**: Phát hiện và phân tích các cấu trúc ngữ pháp trong bài

**Tech Stack:**

```python
def extract_grammar_structures(doc):
    """
    Extract các cấu trúc ngữ pháp từ essay
    """
    structures = []
    
    for sent in doc.sents:
        # Detect adverbial clauses (While, Although...)
        if detect_adverbial_clause(sent):
            structures.append({
                'type': 'adverbial_clause',
                'sentence': sent.text,
                'rephrased': rephrase_adverbial_clause(sent)
            })
        
        # Detect relative clauses (who, which, that)
        if detect_relative_clause(sent):
            structures.append({
                'type': 'relative_clause',
                'sentence': sent.text,
                'rephrased': rephrase_relative_clause(sent)
            })
        
        # Detect conditional sentences
        if detect_conditional(sent):
            structures.append({
                'type': 'conditional',
                'sentence': sent.text,
                'rephrased': rephrase_conditional(sent)
            })
    
    return structures
```

**Tech Stack:**
- **spaCy**: Dependency parsing để detect cấu trúc
- **Custom rules**: Pattern matching cho từng cấu trúc
- **Grammar transformation**: Re-phrase sentences (có thể dùng LLM)

---

### 8. Bài Luận Mẫu (Sample Essays)

**Yêu cầu**: Generate bài luận mẫu ở các band khác nhau

**Tech Stack:**

#### **Option 1: Pre-defined Samples (MVP)**

```python
def get_sample_essay(topic_id, target_band):
    """
    Lấy bài luận mẫu từ database
    """
    samples_database = {
        "topic_1": {
            "band_5.5": "Sample essay text...",
            "band_7.0": "Sample essay text...",
            "band_8.0": "Sample essay text..."
        }
    }
    return samples_database.get(topic_id, {}).get(f"band_{target_band}")
```

**Tech Stack:**
- **Database**: MySQL/PostgreSQL lưu sample essays
- **JSON files**: Lưu samples (đơn giản hơn)

#### **Option 2: LLM Generation (Nâng cấp)**

```python
from openai import OpenAI

client = OpenAI()

def generate_sample_essay(topic, target_band):
    """
    Generate bài luận mẫu bằng LLM
    """
    prompt = f"""
    Write an IELTS Writing Task 2 essay on this topic:
    {topic}
    
    Target band score: {target_band}
    
    Requirements:
    - Use vocabulary appropriate for band {target_band}
    - Follow IELTS essay structure
    - Include clear arguments and examples
    """
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    
    return response.choices[0].message.content
```

**Tech Stack:**
- **OpenAI API**: GPT-3.5/4
- **Anthropic Claude**: Alternative
- **Prompt engineering**: Design prompts để control output

**👉 Recommendation:**
- **MVP**: Pre-defined samples từ database
- **Nâng cấp**: LLM generation (nếu có API)

---

## 📦 Tech Stack Tổng hợp

### **MVP (Minimum Viable Product)**

```python
# Core libraries
import spacy                    # NLP processing
import language_tool_python     # Grammar checking
import textstat                 # Text metrics
from sklearn.ensemble import RandomForestRegressor  # ML scoring (optional)

# Feature extraction
nlp = spacy.load("en_core_web_sm")
grammar_tool = language_tool_python.LanguageTool('en-US')

# Scoring: Rule-based
def score_essay(essay_text, topic_text):
    features = extract_features(essay_text, topic_text)
    scores = score_rule_based(features)
    return scores

# Feedback: Template-based
def generate_feedback(essay_text, scores, errors):
    feedback = generate_template_feedback(scores, errors)
    return feedback
```

**Dependencies:**
```txt
spacy>=3.7.0
language-tool-python>=2.7.0
textstat>=0.7.3
scikit-learn>=1.3.0
numpy>=1.24.0
pandas>=2.0.0
```

---

### **Nâng cấp (Advanced Features)**

```python
# ML Scoring
from transformers import AutoModelForSequenceClassification

# Fine-tuned BERT model
model = AutoModelForSequenceClassification.from_pretrained("./models/ielts-scorer")

# RAG cho Feedback Generation
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.llms import OpenAI

# LLM cho Sample Generation
from openai import OpenAI
```

**Dependencies:**
```txt
# MVP dependencies +
transformers>=4.35.0
torch>=2.1.0
langchain>=0.1.0
google-generativeai>=0.3.0  # Gemini API
faiss-cpu>=1.7.4  # hoặc faiss-gpu nếu có GPU
```

---

## 🔧 Chi tiết Implementation với Gemini API

### **Setup Gemini API**

```python
import google.generativeai as genai

# Configure API key
genai.configure(api_key="YOUR_GEMINI_API_KEY")

# List available models
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(f"Model: {m.name}")
```

**Available Models:**
- `gemini-pro`: Text generation (recommend)
- `gemini-pro-vision`: Text + image (không cần cho project này)
- `models/embedding-001`: Text embeddings cho RAG

### **RAG Implementation với Gemini**

```python
from langchain.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.llms import GoogleGenerativeAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# 1. Load IELTS guidelines documents
loader = TextLoader("data/ielts_guidelines.txt")
documents = loader.load()

# 2. Split documents
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
docs = text_splitter.split_documents(documents)

# 3. Create embeddings và vector store
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
vectorstore = FAISS.from_documents(docs, embeddings)

# 4. Setup LLM
llm = GoogleGenerativeAI(model="gemini-pro", temperature=0.7)

# 5. Create custom prompt template
prompt_template = """You are an IELTS Writing expert. Use the following IELTS Writing guidelines to provide feedback:

{context}

Essay paragraph:
{question}

Provide detailed feedback including:
1. Comments on strengths and weaknesses
2. Specific suggestions for improvement
3. A rewritten version

Feedback:"""

PROMPT = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

# 6. Create RAG chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    chain_type_kwargs={"prompt": PROMPT},
    return_source_documents=True
)

# 7. Generate feedback
result = qa_chain({"query": paragraph_text})
feedback = result["result"]
sources = result["source_documents"]  # Có thể show sources
```

### **Direct LLM (không RAG) cho Sample Essays**

```python
import google.generativeai as genai

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel('gemini-pro')

def generate_sample_essay(topic, target_band):
    prompt = f"""
    Write an IELTS Writing Task 2 essay on this topic:
    {topic}
    
    Target band score: {target_band}
    
    Requirements:
    - Use vocabulary appropriate for band {target_band}
    - Follow IELTS essay structure (introduction, 2 body paragraphs, conclusion)
    - Include clear arguments and specific examples
    - Word count: 250-300 words
    - Use linking words appropriately
    """
    
    response = model.generate_content(prompt)
    return response.text
```

---

## 🔄 AI Service Flow Diagram

### **Tổng quan Flow**

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Service Request Flow                        │
└─────────────────────────────────────────────────────────────────┘

Input: {essay_text, topic_text, topic_id}
    ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 1: Preprocessing & Feature Extraction                     │
│  ─────────────────────────────────────────────────────────────── │
│  • spaCy: Tokenization, POS tagging, Dependency parsing         │
│  • LanguageTool: Grammar error detection                        │
│  • TextStat: Text metrics (word count, readability)             │
│  • Custom extractors: Linking words, paragraph structure       │
└─────────────────────────────────────────────────────────────────┘
    ↓
    Features: {
        word_count, sentence_count,
        grammar_errors, linking_words,
        vocabulary_diversity, ...
    }
    ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 2: Scoring (Hybrid: Rule-based + Fine-tuned Model)       │
│  ─────────────────────────────────────────────────────────────── │
│                                                                  │
│  ┌──────────────────────┐    ┌──────────────────────────────┐ │
│  │  Rule-based Scoring  │    │  Fine-tuned BERT/RoBERTa      │ │
│  │  ──────────────────  │    │  ──────────────────────────  │ │
│  │  • Heuristic rules   │    │  • Load pre-trained model     │ │
│  │  • Domain knowledge  │    │  • Predict band scores       │ │
│  │  • Fast, explainable│    │  • Semantic understanding     │ │
│  └──────────────────────┘    └──────────────────────────────┘ │
│           │                              │                       │
│           └──────────┬───────────────────┘                       │
│                      ↓                                            │
│           ┌─────────────────────┐                                │
│           │  Hybrid Scoring     │                                │
│           │  Weighted Average   │                                │
│           │  rule * 0.4 + ml * 0.6                              │
│           └─────────────────────┘                                │
│                                                                  │
│  Output: {                                                       │
│      overall_band: 8.0,                                         │
│      tr: 8.0, cc: 8.0, lr: 8.0, gra: 8.0,                      │
│      sub_scores: {...}                                          │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 3: Feedback Generation                                    │
│  ─────────────────────────────────────────────────────────────── │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Option A: Template-based (Fallback)                     │ │
│  │  • Pre-defined templates                                  │ │
│  │  • Fill in với scores và errors                           │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Option B: RAG với Gemini API (Primary)                   │ │
│  │  ────────────────────────────────────────────────────────  │ │
│  │  1. RETRIEVAL:                                            │ │
│  │     • Query: "Feedback for TR score 8.0, errors: ..."    │ │
│  │     • Search trong knowledge base (IELTS guidelines)     │ │
│  │     • Retrieve relevant documents                         │ │
│  │                                                           │ │
│  │  2. AUGMENTATION:                                        │ │
│  │     • Combine query + retrieved docs                     │ │
│  │     • Create context for LLM                             │ │
│  │                                                           │ │
│  │  3. GENERATION:                                          │ │
│  │     • Send to Gemini API với context                     │ │
│  │     • Gemini sinh feedback tự nhiên                      │ │
│  │     • Return structured feedback                         │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Output: {                                                       │
│      paragraph_feedback: [...],                                │
│      rewrite_suggestions: [...],                               │
│      tips: [...],                                               │
│      vocabulary: [...],                                         │
│      grammar_structures: [...]                                  │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 4: Additional Features (Optional)                         │
│  ─────────────────────────────────────────────────────────────── │
│  • Sample essays generation (Gemini API)                       │
│  • Vocabulary extraction với definitions                       │
│  • Grammar structure analysis                                   │
└─────────────────────────────────────────────────────────────────┘
    ↓
Output: Complete scoring result với feedback chi tiết
```

---

## 🤔 RAG vs LLM thuần - Sự khác biệt

### **LLM thuần (Direct LLM)**

**Cách hoạt động:**
```
User Query: "How to improve Task Response score?"
    ↓
Direct to LLM (Gemini API)
    ↓
LLM dựa vào training data của nó
    ↓
Response: "To improve Task Response..."
```

**Vấn đề:**
- ❌ **Hallucination**: LLM có thể tự bịa thông tin không chính xác
- ❌ **Không có context cụ thể**: Không biết về IELTS guidelines cụ thể
- ❌ **Khó control**: Không thể đảm bảo LLM dùng đúng guidelines
- ❌ **Không giải thích được**: Không biết LLM dựa vào đâu

**Ví dụ:**
```python
# LLM thuần
response = gemini.generate("How to improve Task Response?")
# → Có thể trả về thông tin không chính xác về IELTS
```

---

### **RAG (Retrieval-Augmented Generation)**

**Cách hoạt động:**
```
User Query: "How to improve Task Response score?"
    ↓
1. RETRIEVAL:
   • Convert query thành embedding
   • Search trong vector database (IELTS guidelines)
   • Retrieve top-k relevant documents
    ↓
2. AUGMENTATION:
   • Combine query + retrieved docs
   • Create context: "Based on IELTS guidelines: [docs]..."
    ↓
3. GENERATION:
   • Send context + query to LLM (Gemini)
   • LLM sinh response dựa trên context có sẵn
    ↓
Response: "According to IELTS guidelines, Task Response..."
```

**Ưu điểm:**
- ✅ **Giảm hallucination**: Dựa trên facts có sẵn trong knowledge base
- ✅ **Có context cụ thể**: Luôn dùng IELTS guidelines chính xác
- ✅ **Có thể cập nhật**: Thêm guidelines mới vào knowledge base
- ✅ **Giải thích được**: Có thể show retrieved documents
- ✅ **Control tốt hơn**: Đảm bảo LLM dùng đúng guidelines

**Ví dụ:**
```python
# RAG với Gemini
# 1. Retrieve relevant IELTS guidelines
docs = vectorstore.similarity_search("Task Response improvement")

# 2. Create context
context = "\n".join([doc.page_content for doc in docs])

# 3. Generate với context
prompt = f"""
Based on these IELTS Writing guidelines:
{context}

Question: How to improve Task Response score?
Answer:
"""

response = gemini.generate(prompt)
# → Trả về thông tin chính xác dựa trên guidelines
```

---

### **So sánh trực quan**

| Aspect | LLM thuần | RAG |
|--------|-----------|-----|
| **Accuracy** | ⚠️ Có thể sai | ✅ Chính xác hơn |
| **Hallucination** | ❌ Có thể bịa | ✅ Giảm đáng kể |
| **Context** | ❌ Generic | ✅ Specific (IELTS guidelines) |
| **Update knowledge** | ❌ Khó | ✅ Dễ (thêm docs vào DB) |
| **Explainability** | ❌ Khó | ✅ Có thể show sources |
| **Cost** | ✅ Rẻ hơn | ⚠️ Tốn hơn một chút |
| **Latency** | ✅ Nhanh hơn | ⚠️ Chậm hơn (có retrieval step) |

---

### **Khi nào dùng gì?**

**Dùng LLM thuần khi:**
- ✅ Generate creative content (sample essays)
- ✅ General questions không cần accuracy cao
- ✅ Cần response nhanh

**Dùng RAG khi:**
- ✅ Cần accuracy cao (feedback generation)
- ✅ Cần dựa trên guidelines cụ thể
- ✅ Cần giải thích được nguồn
- ✅ Cần cập nhật knowledge thường xuyên

**👉 Cho project IELTS Writing:**
- **RAG**: Dùng cho feedback generation (cần accuracy)
- **LLM thuần**: Dùng cho sample essay generation (creative)

---

## 🎯 Roadmap Implementation (Updated)

### **Phase 1: MVP (Fine-tuned Model + RAG)**
- ✅ spaCy cho NLP processing
- ✅ LanguageTool cho grammar checking
- ✅ **Fine-tune BERT/RoBERTa cho scoring** (cần dataset)
- ✅ **RAG với Gemini API cho feedback generation**
- ✅ Template-based fallback nếu RAG fail
- ✅ Pre-defined sample essays

### **Phase 2: ML Enhancement**
- ✅ Improve fine-tuned model với more data
- ✅ Hybrid scoring optimization
- ✅ Improve RAG retrieval quality
- ✅ Fine-tune prompts cho Gemini

### **Phase 3: Advanced Features**
- ✅ Gemini cho sample essay generation
- ✅ Advanced grammar structure analysis
- ✅ Vocabulary extraction với definitions
- ✅ A/B testing và optimization

---

## 💰 Cost Estimation

### **Free/Open-source (MVP)**
- ✅ spaCy: Free
- ✅ LanguageTool: Free
- ✅ scikit-learn: Free
- ✅ TextStat: Free

**Total: $0**

### **Paid Services**
- ✅ **Gemini API**: Free tier generous (60 requests/minute)
- ⚠️ **GPU cho training**: AWS/GCP (~$0.5-2/hour) - chỉ cần khi train model
- ✅ **HuggingFace**: Free để download models

**Cost Breakdown:**
- **Gemini API**: Free tier đủ cho MVP
- **GPU Training**: Chỉ cần khi fine-tune model (có thể dùng Google Colab free)
- **Total MVP cost**: ~$0 (nếu dùng free tiers)

**Recommendation**: 
- Gemini API free tier đủ cho MVP
- GPU training có thể dùng Google Colab free (có giới hạn)

---

## 📚 Tài liệu tham khảo

- **spaCy**: https://spacy.io/usage
- **LanguageTool**: https://github.com/jxmorris12/language_tool_python
- **HuggingFace Transformers**: https://huggingface.co/docs/transformers
- **LangChain**: https://python.langchain.com/
- **OpenAI API**: https://platform.openai.com/docs

---

**Chúc bạn implement thành công! 🚀**
