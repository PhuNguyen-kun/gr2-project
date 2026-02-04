# NLP Training Guide - IELTS Writing Scoring

Tài liệu học NLP cần thiết cho project chấm bài IELTS Writing tự động.

---

## 📚 Mục lục

1. [Kiến thức NLP cơ bản](#1-kiến-thức-nlp-cơ-bản)
2. [Các thư viện Python cần thiết](#2-các-thư-viện-python-cần-thiết)
3. [Pipeline xử lý bài IELTS Writing](#3-pipeline-xử-lý-bài-ielts-writing)
4. [Feature Extraction cho 4 tiêu chí IELTS](#4-feature-extraction-cho-4-tiêu-chí-ielts)
5. [Scoring Methods](#5-scoring-methods)
6. [Thực hành với Code Examples](#6-thực-hành-với-code-examples)
7. [Các khái niệm AI/NLP nâng cao](#7-các-khái-niệm-ainlp-nâng-cao)
8. [Tài liệu tham khảo](#8-tài-liệu-tham-khảo)

---

## 1. Kiến thức NLP cơ bản

### 1.1. Text Preprocessing (Tiền xử lý văn bản)

**Mục đích**: Chuẩn hóa và làm sạch text trước khi phân tích.

**Các bước cơ bản:**

```python
# 1. Lowercasing (chuyển thành chữ thường)
text = "Hello World" → "hello world"

# 2. Tokenization (tách từ)
text = "Hello world" → ["Hello", "world"]

# 3. Sentence Segmentation (tách câu)
text = "Hello. How are you?" → ["Hello.", "How are you?"]

# 4. Remove punctuation (bỏ dấu câu - tùy trường hợp)
text = "Hello, world!" → "Hello world"

# 5. Remove stopwords (bỏ từ dừng - tùy trường hợp)
text = "the cat is on the mat" → ["cat", "mat"]
```

**Lưu ý cho IELTS Writing:**
- **KHÔNG** lowercase hoàn toàn (giữ proper nouns: "London", "IELTS")
- **KHÔNG** remove stopwords (cần để đếm từ, phân tích grammar)
- **CẦN** giữ punctuation để phân tích câu

---

### 1.2. Part-of-Speech (POS) Tagging

**Mục đích**: Xác định từ loại của mỗi từ (noun, verb, adjective...)

**Ví dụ:**
```python
text = "The cat sat on the mat"
POS tags: [("The", "DT"), ("cat", "NN"), ("sat", "VBD"), ("on", "IN"), ("the", "DT"), ("mat", "NN")]
```

**Ứng dụng cho IELTS:**
- Đếm số lượng động từ, danh từ → đánh giá Grammatical Range
- Phát hiện lỗi ngữ pháp (ví dụ: động từ không chia đúng)

---

### 1.3. Named Entity Recognition (NER)

**Mục đích**: Nhận diện tên riêng (person, location, organization...)

**Ví dụ:**
```python
text = "I visited London last year"
NER: [("London", "GPE")]  # GPE = Geopolitical Entity
```

**Ứng dụng cho IELTS:**
- Phát hiện proper nouns → đánh giá Lexical Resource (dùng từ vựng đa dạng)

---

### 1.4. Dependency Parsing

**Mục đích**: Phân tích cấu trúc ngữ pháp của câu (subject, object, verb...)

**Ví dụ:**
```
"The cat sat on the mat"
Dependencies:
- cat ← subject of → sat
- mat ← object of → on
- on ← modifier of → sat
```

**Ứng dụng cho IELTS:**
- Phát hiện cấu trúc câu phức tạp → đánh giá Grammatical Range
- Phát hiện lỗi cấu trúc câu

---

### 1.5. N-grams

**Mục đích**: Tách text thành các chuỗi N từ liên tiếp

**Ví dụ:**
```python
text = "the cat sat"
Unigrams (1-gram): ["the", "cat", "sat"]
Bigrams (2-gram): ["the cat", "cat sat"]
Trigrams (3-gram): ["the cat sat"]
```

**Ứng dụng cho IELTS:**
- Phân tích collocations (cụm từ thường đi cùng nhau)
- Phát hiện lỗi dùng từ không tự nhiên

---

## 2. Các thư viện Python cần thiết

### 2.1. spaCy

**Mục đích**: NLP library mạnh mẽ, có sẵn models

**Cài đặt:**
```bash
pip install spacy
python -m spacy download en_core_web_sm  # Model tiếng Anh nhỏ (nhanh)
python -m spacy download en_core_web_md   # Model tiếng Anh vừa (có word vectors)
```

**Sử dụng cơ bản:**
```python
import spacy

# Load model
nlp = spacy.load("en_core_web_sm")

# Process text
doc = nlp("The cat sat on the mat")

# Tokenization
for token in doc:
    print(token.text, token.pos_, token.dep_)

# Sentence segmentation
for sent in doc.sents:
    print(sent.text)

# Named Entity Recognition
for ent in doc.ents:
    print(ent.text, ent.label_)
```

**Features spaCy cung cấp:**
- ✅ Tokenization
- ✅ POS tagging
- ✅ Dependency parsing
- ✅ Named Entity Recognition
- ✅ Sentence segmentation
- ✅ Word vectors (với model md/lg)

---

### 2.2. NLTK

**Mục đích**: Natural Language Toolkit - library cổ điển, nhiều tools

**Cài đặt:**
```bash
pip install nltk
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

**Sử dụng:**
```python
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords

# Tokenization
tokens = word_tokenize("Hello world")
sentences = sent_tokenize("Hello. How are you?")

# Stopwords
stop_words = set(stopwords.words('english'))
```

**So sánh với spaCy:**
- NLTK: Nhiều tools, nhưng chậm hơn
- spaCy: Nhanh hơn, production-ready → **Recommend dùng spaCy**

---

### 2.3. LanguageTool

**Mục đích**: Grammar checker - phát hiện lỗi ngữ pháp và chính tả

**Cài đặt:**
```bash
pip install language-tool-python
```

**Sử dụng:**
```python
import language_tool_python

tool = language_tool_python.LanguageTool('en-US')

text = "I are happy"  # Lỗi ngữ pháp
matches = tool.check(text)

for match in matches:
    print(f"Error: {match.message}")
    print(f"Suggestions: {match.replacements}")
```

**Ứng dụng cho IELTS:**
- Đếm số lỗi ngữ pháp → đánh giá Grammatical Accuracy
- Gợi ý sửa lỗi → feedback cho user

---

### 2.4. scikit-learn

**Mục đích**: Machine Learning library - dùng để train model scoring

**Cài đặt:**
```bash
pip install scikit-learn
```

**Sử dụng:**
```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# Train model để predict band score
model = RandomForestRegressor()
model.fit(X_train, y_train)  # X = features, y = band scores
predictions = model.predict(X_test)
```

**Ứng dụng cho IELTS:**
- Train model regression để predict band score từ features

---

### 2.5. TextStat

**Mục đích**: Tính toán các metrics về text (readability, complexity...)

**Cài đặt:**
```bash
pip install textstat
```

**Sử dụng:**
```python
import textstat

text = "Your essay text here"

# Word count
word_count = textstat.lexicon_count(text)

# Sentence count
sentence_count = textstat.sentence_count(text)

# Average sentence length
avg_sentence_length = textstat.avg_sentence_length(text)

# Flesch Reading Ease (độ dễ đọc)
flesch_score = textstat.flesch_reading_ease(text)
```

---

## 3. Pipeline xử lý bài IELTS Writing

### 3.1. Flow tổng quan

```
Input: Essay Text + Topic
    ↓
1. Preprocessing
    ↓
2. Feature Extraction
    ├── Task Response (TR)
    ├── Coherence & Cohesion (CC)
    ├── Lexical Resource (LR)
    └── Grammatical Range & Accuracy (GRA)
    ↓
3. Scoring
    ├── Rule-based (heuristic)
    └── ML-based (model)
    ↓
4. Generate Feedback
    ↓
Output: Band Score + Detailed Feedback
```

---

### 3.2. Preprocessing Pipeline

```python
def preprocess_essay(text):
    """
    Tiền xử lý bài essay
    """
    # 1. Load spaCy model
    nlp = spacy.load("en_core_web_sm")
    doc = nlp(text)
    
    # 2. Extract sentences
    sentences = [sent.text for sent in doc.sents]
    
    # 3. Extract tokens
    tokens = [token.text for token in doc]
    
    # 4. Count words (không tính punctuation)
    word_count = len([token for token in doc if not token.is_punct])
    
    # 5. Extract POS tags
    pos_tags = [(token.text, token.pos_) for token in doc]
    
    return {
        'text': text,
        'doc': doc,
        'sentences': sentences,
        'tokens': tokens,
        'word_count': word_count,
        'sentence_count': len(sentences),
        'pos_tags': pos_tags
    }
```

---

## 4. Feature Extraction cho 4 tiêu chí IELTS

### 4.1. Task Response (TR) - Trả lời đúng đề bài

**Các features cần extract:**

```python
def extract_tr_features(essay_text, topic_text):
    """
    Extract features cho Task Response
    """
    features = {}
    
    # 1. Word count (IELTS yêu cầu tối thiểu 250 từ)
    features['word_count'] = len(essay_text.split())
    features['meets_minimum'] = 1 if features['word_count'] >= 250 else 0
    
    # 2. Topic relevance (keyword matching)
    topic_keywords = extract_keywords(topic_text)  # Từ khóa trong đề bài
    essay_keywords = extract_keywords(essay_text)
    
    # Tính overlap giữa topic keywords và essay keywords
    overlap = len(set(topic_keywords) & set(essay_keywords))
    features['topic_relevance'] = overlap / len(topic_keywords) if topic_keywords else 0
    
    # 3. Position statement (có câu thesis statement không?)
    # Thường ở đầu hoặc cuối đoạn đầu
    features['has_position'] = detect_position_statement(essay_text)
    
    # 4. Argument structure (có đủ arguments không?)
    # Đếm số đoạn body (thường 2-3 đoạn)
    features['paragraph_count'] = count_paragraphs(essay_text)
    features['has_conclusion'] = detect_conclusion(essay_text)
    
    return features
```

**Scoring heuristic:**
- Word count < 250 → TR ≤ 5.0
- Topic relevance cao + có position + có arguments → TR ≥ 7.0

---

### 4.2. Coherence & Cohesion (CC) - Tính mạch lạc và liên kết

**Các features cần extract:**

```python
def extract_cc_features(doc, sentences):
    """
    Extract features cho Coherence & Cohesion
    """
    features = {}
    
    # 1. Linking words/phrases (however, moreover, therefore...)
    linking_words = [
        'however', 'moreover', 'furthermore', 'therefore', 'consequently',
        'on the other hand', 'in addition', 'for example', 'for instance',
        'firstly', 'secondly', 'finally', 'in conclusion', 'to sum up'
    ]
    
    linking_count = sum(1 for token in doc if token.text.lower() in linking_words)
    features['linking_word_count'] = linking_count
    features['linking_word_density'] = linking_count / len(sentences) if sentences else 0
    
    # 2. Paragraph structure
    features['paragraph_count'] = count_paragraphs(doc.text)
    features['avg_sentences_per_paragraph'] = len(sentences) / features['paragraph_count'] if features['paragraph_count'] > 0 else 0
    
    # 3. Pronoun reference (this, that, these, those...)
    pronouns = ['this', 'that', 'these', 'those', 'it', 'they', 'them']
    pronoun_count = sum(1 for token in doc if token.text.lower() in pronouns)
    features['pronoun_count'] = pronoun_count
    
    # 4. Repetition (từ lặp lại quá nhiều → cohesion kém)
    # Tính type-token ratio (unique words / total words)
    unique_words = len(set([token.text.lower() for token in doc if not token.is_punct]))
    total_words = len([token for token in doc if not token.is_punct])
    features['type_token_ratio'] = unique_words / total_words if total_words > 0 else 0
    
    # 5. Sentence length variation (câu dài ngắn đan xen → tốt)
    sentence_lengths = [len(sent.split()) for sent in sentences]
    features['sentence_length_variance'] = np.var(sentence_lengths) if sentence_lengths else 0
    
    return features
```

**Scoring heuristic:**
- Nhiều linking words + paragraph structure tốt → CC ≥ 7.0
- Ít linking words + lặp từ nhiều → CC ≤ 5.0

---

### 4.3. Lexical Resource (LR) - Từ vựng

**Các features cần extract:**

```python
def extract_lr_features(doc):
    """
    Extract features cho Lexical Resource
    """
    features = {}
    
    # 1. Vocabulary diversity (type-token ratio)
    unique_words = len(set([token.text.lower() for token in doc if not token.is_punct]))
    total_words = len([token for token in doc if not token.is_punct])
    features['type_token_ratio'] = unique_words / total_words if total_words > 0 else 0
    
    # 2. Advanced vocabulary (từ vựng band 7+)
    # Có thể dùng word frequency list hoặc word embeddings
    advanced_words = load_advanced_vocabulary_list()  # List từ vựng band 7+
    essay_words = [token.text.lower() for token in doc if not token.is_punct]
    advanced_count = sum(1 for word in essay_words if word in advanced_words)
    features['advanced_vocab_count'] = advanced_count
    features['advanced_vocab_ratio'] = advanced_count / total_words if total_words > 0 else 0
    
    # 3. Word length (từ dài thường là từ vựng phức tạp hơn)
    avg_word_length = np.mean([len(token.text) for token in doc if not token.is_punct])
    features['avg_word_length'] = avg_word_length
    
    # 4. Collocations (cụm từ tự nhiên)
    # Ví dụ: "make a decision" tốt hơn "do a decision"
    features['collocation_score'] = check_collocations(doc)
    
    # 5. Spelling errors (dùng LanguageTool)
    tool = language_tool_python.LanguageTool('en-US')
    matches = tool.check(doc.text)
    spelling_errors = [m for m in matches if m.category == 'TYPOS']
    features['spelling_error_count'] = len(spelling_errors)
    
    return features
```

**Scoring heuristic:**
- TTR cao + nhiều advanced vocab + ít lỗi chính tả → LR ≥ 7.0
- TTR thấp + từ đơn giản + nhiều lỗi chính tả → LR ≤ 5.0

---

### 4.4. Grammatical Range & Accuracy (GRA) - Ngữ pháp

**Các features cần extract:**

```python
def extract_gra_features(doc, essay_text):
    """
    Extract features cho Grammatical Range & Accuracy
    """
    features = {}
    
    # 1. Grammar errors (dùng LanguageTool)
    tool = language_tool_python.LanguageTool('en-US')
    matches = tool.check(essay_text)
    grammar_errors = [m for m in matches if m.category != 'TYPOS']
    features['grammar_error_count'] = len(grammar_errors)
    features['grammar_error_rate'] = len(grammar_errors) / len(doc.sents) if doc.sents else 0
    
    # 2. Sentence complexity (câu đơn vs câu phức)
    simple_sentences = 0
    complex_sentences = 0
    
    for sent in doc.sents:
        # Đếm số clauses (có thể dựa vào số verbs)
        verb_count = sum(1 for token in sent if token.pos_ == 'VERB')
        if verb_count == 1:
            simple_sentences += 1
        else:
            complex_sentences += 1
    
    features['simple_sentence_count'] = simple_sentences
    features['complex_sentence_count'] = complex_sentences
    features['complexity_ratio'] = complex_sentences / len(list(doc.sents)) if doc.sents else 0
    
    # 3. Grammatical structures variety
    # Đếm các cấu trúc: passive voice, conditional, relative clauses...
    features['passive_voice_count'] = count_passive_voice(doc)
    features['conditional_count'] = count_conditionals(doc)
    features['relative_clause_count'] = count_relative_clauses(doc)
    
    # 4. Verb forms variety
    # Đếm các thì: present, past, perfect, continuous...
    verb_forms = extract_verb_forms(doc)
    features['verb_form_variety'] = len(set(verb_forms))
    
    # 5. Sentence length variation
    sentence_lengths = [len(sent.split()) for sent in doc.sents]
    features['avg_sentence_length'] = np.mean(sentence_lengths) if sentence_lengths else 0
    features['sentence_length_variance'] = np.var(sentence_lengths) if sentence_lengths else 0
    
    return features
```

**Scoring heuristic:**
- Ít lỗi ngữ pháp + nhiều cấu trúc phức tạp → GRA ≥ 7.0
- Nhiều lỗi ngữ pháp + chỉ câu đơn → GRA ≤ 5.0

---

## 5. Scoring Methods

### 5.1. Rule-based Scoring (Heuristic)

**Ưu điểm**: Đơn giản, dễ giải thích, không cần training data

**Nhược điểm**: Khó cover hết các trường hợp

**Ví dụ:**

```python
def score_tr_rule_based(features):
    """
    Scoring Task Response bằng rule-based
    """
    score = 5.0  # Base score
    
    # Word count
    if features['word_count'] < 250:
        score = min(score, 5.0)
    elif features['word_count'] >= 250:
        score += 0.5
    
    # Topic relevance
    if features['topic_relevance'] > 0.7:
        score += 1.0
    elif features['topic_relevance'] > 0.5:
        score += 0.5
    
    # Position statement
    if features['has_position']:
        score += 0.5
    
    # Arguments
    if features['paragraph_count'] >= 3:
        score += 0.5
    
    return min(score, 9.0)  # Cap at 9.0
```

---

### 5.2. ML-based Scoring (Model)

**Ưu điểm**: Có thể học từ data, chính xác hơn nếu có dataset tốt

**Nhược điểm**: Cần training data, khó giải thích

**Ví dụ:**

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import pandas as pd

def train_scoring_model(dataset_path):
    """
    Train model để predict band score
    """
    # Load dataset (essays với band scores)
    df = pd.read_csv(dataset_path)
    
    # Extract features cho tất cả essays
    X = []  # Features
    y = []  # Band scores
    
    for _, row in df.iterrows():
        features = extract_all_features(row['essay_text'], row['topic'])
        X.append(features)
        y.append(row['band_score'])
    
    # Train model
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    
    model = RandomForestRegressor(n_estimators=100)
    model.fit(X_train, y_train)
    
    # Evaluate
    score = model.score(X_test, y_test)
    print(f"Model R² score: {score}")
    
    return model

def score_with_model(model, features):
    """
    Predict band score bằng model
    """
    return model.predict([features])[0]
```

---

### 5.3. Hybrid Approach (Recommend)

**Kết hợp rule-based + ML:**

```python
def score_essay_hybrid(essay_text, topic_text, ml_model=None):
    """
    Scoring bằng hybrid approach
    """
    # Extract features
    features = extract_all_features(essay_text, topic_text)
    
    # Rule-based scores
    tr_score = score_tr_rule_based(features['tr'])
    cc_score = score_cc_rule_based(features['cc'])
    lr_score = score_lr_rule_based(features['lr'])
    gra_score = score_gra_rule_based(features['gra'])
    
    # ML adjustment (nếu có model)
    if ml_model:
        ml_prediction = ml_model.predict([flatten_features(features)])[0]
        # Average với rule-based
        overall_score = (tr_score + cc_score + lr_score + gra_score) / 4
        final_score = (overall_score + ml_prediction) / 2
    else:
        final_score = (tr_score + cc_score + lr_score + gra_score) / 4
    
    return {
        'overall': round(final_score, 1),
        'tr': round(tr_score, 1),
        'cc': round(cc_score, 1),
        'lr': round(lr_score, 1),
        'gra': round(gra_score, 1)
    }
```

---

## 6. Thực hành với Code Examples

### 6.1. Complete Example: Score một essay

```python
import spacy
import language_tool_python
import numpy as np

# Load models
nlp = spacy.load("en_core_web_sm")
grammar_tool = language_tool_python.LanguageTool('en-US')

def score_ielts_essay(essay_text, topic_text):
    """
    Complete pipeline để chấm bài IELTS Writing
    """
    # 1. Preprocessing
    doc = nlp(essay_text)
    sentences = [sent.text for sent in doc.sents]
    
    # 2. Extract features
    tr_features = extract_tr_features(essay_text, topic_text)
    cc_features = extract_cc_features(doc, sentences)
    lr_features = extract_lr_features(doc)
    gra_features = extract_gra_features(doc, essay_text)
    
    # 3. Scoring
    tr_score = score_tr_rule_based(tr_features)
    cc_score = score_cc_rule_based(cc_features)
    lr_score = score_lr_rule_based(lr_features)
    gra_score = score_gra_rule_based(gra_features)
    
    # 4. Overall score
    overall = (tr_score + cc_score + lr_score + gra_score) / 4
    
    # 5. Generate feedback
    feedback = generate_feedback(
        tr_features, cc_features, lr_features, gra_features,
        tr_score, cc_score, lr_score, gra_score
    )
    
    return {
        'overall_band': round(overall, 1),
        'scores': {
            'task_response': round(tr_score, 1),
            'coherence_cohesion': round(cc_score, 1),
            'lexical_resource': round(lr_score, 1),
            'grammatical_range_accuracy': round(gra_score, 1)
        },
        'feedback': feedback
    }

# Test
essay = """
Some people believe that technology has made our lives more complicated. 
However, I disagree with this view. In my opinion, technology has simplified 
many aspects of daily life. For example, smartphones allow us to communicate 
instantly with people around the world. Furthermore, online shopping saves 
us time and effort. Therefore, I believe technology has improved our quality of life.
"""

topic = "Some people think technology makes life more complicated. Do you agree or disagree?"

result = score_ielts_essay(essay, topic)
print(result)
```

---

### 6.2. Generate Feedback

```python
def generate_feedback(features_dict, scores_dict):
    """
    Generate feedback chi tiết cho user
    """
    feedback = {
        'strengths': [],
        'weaknesses': [],
        'suggestions': []
    }
    
    # Task Response feedback
    if features_dict['tr']['word_count'] < 250:
        feedback['weaknesses'].append("Your essay is too short. Aim for at least 250 words.")
    
    if features_dict['tr']['topic_relevance'] < 0.5:
        feedback['weaknesses'].append("Your essay doesn't fully address the topic.")
    
    # Coherence & Cohesion feedback
    if features_dict['cc']['linking_word_count'] < 3:
        feedback['suggestions'].append("Use more linking words (however, moreover, therefore) to connect ideas.")
    
    # Lexical Resource feedback
    if features_dict['lr']['type_token_ratio'] < 0.6:
        feedback['suggestions'].append("Try to use more varied vocabulary. Avoid repeating the same words.")
    
    # Grammatical Range & Accuracy feedback
    if features_dict['gra']['grammar_error_count'] > 5:
        feedback['weaknesses'].append(f"You have {features_dict['gra']['grammar_error_count']} grammar errors. Review your grammar carefully.")
    
    if features_dict['gra']['complexity_ratio'] < 0.3:
        feedback['suggestions'].append("Try to use more complex sentence structures (compound and complex sentences).")
    
    return feedback
```

---

## 7. Các khái niệm AI/NLP nâng cao

### 7.1. Fine-tuning (Fine-tuning)

#### 7.1.1. Khái niệm

**Fine-tuning** là quá trình **huấn luyện lại** một model đã được pre-trained (đã học trước) trên một **dataset mới** để phù hợp với **task cụ thể** của bạn.

#### 7.1.2. Ví dụ dễ hiểu

**Tưởng tượng:**
- Bạn có một **người học tiếng Anh** đã học rất nhiều từ vựng và ngữ pháp (pre-trained model)
- Bây giờ bạn muốn người này **chuyên về chấm bài IELTS Writing** (fine-tuning)
- Bạn cho người này đọc **hàng trăm bài IELTS essay** với band scores (training data)
- Sau đó người này sẽ **giỏi hơn** trong việc chấm IELTS Writing

#### 7.1.3. Quy trình Fine-tuning

```
1. Pre-trained Model (đã học sẵn)
   ↓
2. Load weights của model
   ↓
3. Thêm/tùy chỉnh layers cuối cùng (cho task mới)
   ↓
4. Train lại trên dataset của bạn (IELTS essays)
   ↓
5. Model mới phù hợp với task chấm IELTS
```

#### 7.1.4. Code Example

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from transformers import TrainingArguments, Trainer
import torch

# 1. Load pre-trained model (ví dụ: BERT)
model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-uncased",
    num_labels=1  # Regression: predict band score 0-9
)

tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

# 2. Prepare your dataset (IELTS essays với band scores)
def prepare_dataset(essays, scores):
    """
    essays: List of essay texts
    scores: List of band scores (0-9)
    """
    encodings = tokenizer(essays, truncation=True, padding=True, max_length=512)
    return {
        'input_ids': encodings['input_ids'],
        'attention_mask': encodings['attention_mask'],
        'labels': scores
    }

# 3. Fine-tune
training_args = TrainingArguments(
    output_dir='./results',
    num_train_epochs=3,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    warmup_steps=500,
    weight_decay=0.01,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
)

trainer.train()
```

#### 7.1.5. Ưu điểm Fine-tuning

- ✅ **Tận dụng kiến thức có sẵn**: Model đã biết tiếng Anh, chỉ cần học thêm về IELTS
- ✅ **Cần ít data hơn**: Không cần train từ đầu
- ✅ **Nhanh hơn**: Train nhanh hơn so với train từ đầu
- ✅ **Hiệu quả cao**: Thường cho kết quả tốt hơn rule-based

#### 7.1.6. Nhược điểm Fine-tuning

- ❌ **Cần dataset**: Cần nhiều bài IELTS essay với band scores chuẩn
- ❌ **Tốn tài nguyên**: Cần GPU để train (nếu model lớn)
- ❌ **Khó giải thích**: Khó biết model quyết định như thế nào (black box)

---

### 7.2. RAG (Retrieval-Augmented Generation)

#### 7.2.1. Khái niệm

**RAG** là kỹ thuật kết hợp **Retrieval** (tìm kiếm) và **Generation** (sinh text) để tạo ra câu trả lời dựa trên **knowledge base** có sẵn.

#### 7.2.2. Ví dụ dễ hiểu

**Tưởng tượng:**
- Bạn có một **thư viện sách** về IELTS Writing (knowledge base)
- Khi có câu hỏi: "Làm sao để đạt band 7.0?"
- **Bước 1**: Tìm trong thư viện những đoạn văn liên quan (Retrieval)
- **Bước 2**: Dựa vào những đoạn đó, **sinh ra** câu trả lời (Generation)

#### 7.2.3. Quy trình RAG

```
User Query: "How to improve Task Response?"
    ↓
1. RETRIEVAL: Tìm trong knowledge base
   - Tìm các đoạn văn về Task Response
   - Tìm các bài essay mẫu band 7+
   - Tìm các tips về Task Response
    ↓
2. AUGMENTATION: Kết hợp query + retrieved documents
    ↓
3. GENERATION: LLM sinh ra câu trả lời dựa trên context
    ↓
Output: "To improve Task Response, you should..."
```

#### 7.2.4. Code Example

```python
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.llms import OpenAI
from langchain.chains import RetrievalQA

# 1. Tạo knowledge base (IELTS Writing guidelines, sample essays)
knowledge_base = [
    "Task Response requires addressing all parts of the question...",
    "Band 7.0 essays typically have clear position statements...",
    "Coherence & Cohesion involves using linking words...",
    # ... nhiều documents khác
]

# 2. Embed và lưu vào vector store
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_texts(knowledge_base, embeddings)

# 3. Tạo RAG chain
llm = OpenAI()
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever()
)

# 4. Query
query = "How to improve Task Response score?"
answer = qa_chain.run(query)
print(answer)
```

#### 7.2.5. Ưu điểm RAG

- ✅ **Có thể cập nhật knowledge**: Thêm documents mới vào knowledge base
- ✅ **Giảm hallucination**: Dựa trên facts có sẵn, không tự bịa
- ✅ **Giải thích được**: Có thể show retrieved documents
- ✅ **Không cần fine-tune**: Dùng pre-trained LLM, chỉ cần knowledge base

#### 7.2.6. Nhược điểm RAG

- ❌ **Cần knowledge base tốt**: Phải có documents chất lượng
- ❌ **Phụ thuộc retrieval**: Nếu không tìm được relevant docs → kết quả kém
- ❌ **Tốn chi phí**: Cần LLM API (OpenAI, Claude...) → tốn tiền

#### 7.2.7. RAG có phù hợp với project IELTS Writing không?

**Câu trả lời: CÓ, nhưng ở một số use cases cụ thể:**

✅ **Phù hợp cho:**
- **Generate feedback**: Dựa trên IELTS guidelines để sinh feedback
- **Answer questions**: Trả lời câu hỏi về IELTS Writing
- **Provide examples**: Đưa ra ví dụ bài essay mẫu

❌ **KHÔNG phù hợp cho:**
- **Scoring**: Chấm điểm cần tính toán chính xác, không phải generation
- **Feature extraction**: Cần logic cụ thể, không phải retrieval

---

### 7.3. Transfer Learning

#### 7.3.1. Khái niệm

**Transfer Learning** là kỹ thuật **chuyển kiến thức** từ một task này sang task khác.

**Ví dụ:**
- Model đã học **phân loại sentiment** (tích cực/tiêu cực)
- Bây giờ dùng model đó để học **phân loại spam email**
- Model sẽ học nhanh hơn vì đã biết về text classification

#### 7.3.2. So sánh với Fine-tuning

- **Transfer Learning**: Khái niệm tổng quát
- **Fine-tuning**: Một cách cụ thể để làm Transfer Learning

#### 7.3.3. Áp dụng vào IELTS Writing

```
Pre-trained Model (BERT, RoBERTa)
    ↓
Transfer Learning
    ↓
Fine-tune trên IELTS essays
    ↓
Model chấm IELTS Writing
```

---

### 7.4. Pre-trained Models

#### 7.4.1. Khái niệm

**Pre-trained Models** là các model đã được **train sẵn** trên dataset lớn, có sẵn để sử dụng.

#### 7.4.2. Các Pre-trained Models phổ biến

**BERT (Bidirectional Encoder Representations from Transformers)**
- **Mục đích**: Text understanding
- **Use case**: Classification, NER, Q&A
- **Áp dụng IELTS**: Có thể dùng để extract features, classify essays

**RoBERTa (Robustly Optimized BERT)**
- **Mục đích**: Cải tiến của BERT
- **Use case**: Tương tự BERT nhưng tốt hơn
- **Áp dụng IELTS**: Tương tự BERT

**GPT (Generative Pre-trained Transformer)**
- **Mục đích**: Text generation
- **Use case**: Generate text, completion
- **Áp dụng IELTS**: Generate feedback, rewrite suggestions

**spaCy Models**
- **Mục đích**: NLP tasks (POS, NER, parsing)
- **Use case**: Tokenization, parsing, NER
- **Áp dụng IELTS**: Feature extraction (đã dùng trong project)

#### 7.4.3. Khi nào dùng Pre-trained Models?

✅ **Nên dùng khi:**
- Bạn có ít data
- Task của bạn tương tự task model đã học
- Muốn tiết kiệm thời gian và tài nguyên

❌ **Không nên dùng khi:**
- Task của bạn quá khác biệt
- Bạn có đủ data và tài nguyên để train từ đầu
- Cần model nhỏ gọn (pre-trained models thường lớn)

---

### 7.5. Feature Engineering vs Deep Learning

#### 7.5.1. Feature Engineering (Traditional ML)

**Khái niệm**: Tự tay **thiết kế features** dựa trên domain knowledge.

**Ví dụ cho IELTS:**
```python
features = {
    'word_count': 250,
    'linking_word_count': 5,
    'grammar_error_count': 2,
    'type_token_ratio': 0.65,
    # ... các features khác
}
```

**Ưu điểm:**
- ✅ Dễ giải thích
- ✅ Không cần nhiều data
- ✅ Nhanh, không cần GPU

**Nhược điểm:**
- ❌ Cần domain expertise
- ❌ Có thể bỏ sót features quan trọng
- ❌ Khó scale

#### 7.5.2. Deep Learning (End-to-end)

**Khái niệm**: Model **tự học features** từ raw text.

**Ví dụ:**
```python
# Input: Raw essay text
# Model tự extract features và predict band score
model.predict("Your essay text here...")
```

**Ưu điểm:**
- ✅ Tự động học features
- ✅ Có thể học patterns phức tạp
- ✅ Không cần domain expertise nhiều

**Nhược điểm:**
- ❌ Cần nhiều data
- ❌ Khó giải thích (black box)
- ❌ Tốn tài nguyên (GPU)

#### 7.5.3. Hybrid Approach (Recommend cho project)

**Kết hợp cả 2:**

```python
# 1. Feature Engineering (rule-based)
rule_features = extract_features_rule_based(essay)

# 2. Deep Learning (pre-trained model)
dl_features = extract_features_deep_learning(essay)

# 3. Combine
combined_features = combine(rule_features, dl_features)

# 4. Predict
band_score = model.predict(combined_features)
```

---

### 7.6. Áp dụng vào Project IELTS Writing

#### 7.6.1. Phân tích Format từ EXAMPLE.md

Dựa vào ví dụ thực tế, output cần có:

1. **Overall Band Score**: 8.0
2. **4 tiêu chí với điểm số**:
   - Task Response (TR): 8.0
   - Coherence & Cohesion (CC): 8.0
   - Grammatical Range & Accuracy (GRA): 8.0
   - Lexical Resource (LR): 8.0
3. **Sub-scores** cho từng aspect:
   - TR: Relevance (8), Clarity (8), Depth (7), Format (8), Examples (7), Word Count (9)
4. **Feedback chi tiết**:
   - Comments cho từng đoạn văn
   - Gợi ý rewrite
   - Từ vựng liên quan
   - Cấu trúc ngữ pháp

#### 7.6.2. Kiến trúc đề xuất cho Project

```
Input: Essay Text + Topic
    ↓
┌─────────────────────────────────────┐
│  1. Feature Extraction              │
│  - Rule-based (spaCy, LanguageTool) │
│  - Deep Learning (BERT embeddings) │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  2. Scoring                         │
│  - Rule-based heuristic             │
│  - ML model (fine-tuned BERT)       │
│  - Hybrid (combine cả 2)            │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  3. Feedback Generation             │
│  - Template-based                   │
│  - RAG (nếu dùng LLM)               │
└─────────────────────────────────────┘
    ↓
Output: Band Scores + Detailed Feedback
```

#### 7.6.3. Các phương pháp áp dụng

**A. Feature Extraction**

**Dùng Feature Engineering (rule-based):**
- ✅ Word count, sentence count
- ✅ Linking words, paragraph structure
- ✅ Grammar errors (LanguageTool)
- ✅ Vocabulary diversity (type-token ratio)

**Dùng Deep Learning (optional):**
- ✅ BERT embeddings để extract semantic features
- ✅ Pre-trained models để detect writing quality

**B. Scoring**

**Option 1: Rule-based (Bắt đầu với cái này)**
- ✅ Đơn giản, dễ implement
- ✅ Dễ giải thích
- ✅ Không cần dataset

**Option 2: Fine-tuned Model (Nâng cấp sau)**
- ✅ Cần dataset IELTS essays với band scores
- ✅ Fine-tune BERT/RoBERTa để predict band score
- ✅ Chính xác hơn rule-based

**Option 3: Hybrid (Best)**
- ✅ Kết hợp rule-based + ML model
- ✅ Cân bằng giữa accuracy và explainability

**C. Feedback Generation**

**Option 1: Template-based**
- ✅ Đơn giản, dễ control
- ✅ Dựa trên features và scores

**Option 2: RAG (Nếu có LLM API)**
- ✅ Sinh feedback tự nhiên hơn
- ✅ Dựa trên IELTS guidelines trong knowledge base

#### 7.6.4. Dataset cần thiết

**Cho Fine-tuning Scoring Model:**

**Cần:**
- **IELTS essays** (hàng trăm đến hàng nghìn bài)
- **Band scores** cho mỗi bài (0-9)
- **4 tiêu chí scores** (TR, CC, LR, GRA) - optional nhưng tốt

**Nguồn dataset:**
- Kaggle: "IELTS essay dataset"
- IELTS websites: Sample essays với band scores
- Tự thu thập: Từ IELTS practice tests

**Cho RAG Feedback Generation:**

**Cần:**
- **IELTS Writing guidelines** (official band descriptors)
- **Sample essays** với feedback chi tiết
- **Tips và best practices** về IELTS Writing

#### 7.6.5. Roadmap Implementation

**Phase 1: MVP (Rule-based)**
1. ✅ Feature extraction với spaCy, LanguageTool
2. ✅ Rule-based scoring cho 4 tiêu chí
3. ✅ Template-based feedback generation
4. ✅ Test với sample essays

**Phase 2: ML Enhancement**
1. ✅ Thu thập dataset IELTS essays
2. ✅ Fine-tune BERT để predict band score
3. ✅ Hybrid scoring (rule-based + ML)
4. ✅ Evaluate và compare với rule-based

**Phase 3: Advanced Features**
1. ✅ RAG cho feedback generation (nếu có LLM API)
2. ✅ Improve feature extraction với deep learning
3. ✅ A/B testing và optimization

---

### 7.7. Kết luận về các khái niệm AI

**Cho Project IELTS Writing:**

1. **Bắt đầu với Rule-based + Feature Engineering**
   - Đơn giản, không cần dataset
   - Dễ implement và giải thích

2. **Nâng cấp với Fine-tuning (nếu có dataset)**
   - Fine-tune BERT/RoBERTa để scoring
   - Hybrid với rule-based

3. **RAG chỉ dùng cho Feedback Generation (optional)**
   - Không dùng cho scoring
   - Chỉ dùng nếu có LLM API và muốn feedback tự nhiên hơn

**Không cần:**
- ❌ Train model từ đầu (quá tốn tài nguyên)
- ❌ RAG cho scoring (không phù hợp)
- ❌ Deep learning phức tạp ngay từ đầu (overkill)

---

## 8. Tài liệu tham khảo

### 7.1. Official Documentation

- **spaCy**: https://spacy.io/usage
- **LanguageTool**: https://github.com/jxmorris12/language_tool_python
- **scikit-learn**: https://scikit-learn.org/stable/
- **NLTK**: https://www.nltk.org/

### 7.2. IELTS Resources

- **IELTS Band Descriptors**: Tìm trên Google "IELTS Writing Band Descriptors"
- **IELTS Essay Samples**: Kaggle datasets, IELTS websites

### 7.3. NLP Tutorials

- **spaCy Course**: https://course.spacy.io/
- **NLP with Python**: https://www.nltk.org/book/

### 8.1. Official Documentation

- **spaCy**: https://spacy.io/usage
- **LanguageTool**: https://github.com/jxmorris12/language_tool_python
- **scikit-learn**: https://scikit-learn.org/stable/
- **NLTK**: https://www.nltk.org/
- **Fine-tuning**: https://huggingface.co/docs/transformers/training
- **RAG**: https://python.langchain.com/docs/use_cases/question_answering/
- **BERT**: https://huggingface.co/bert-base-uncased

### 8.2. IELTS Resources

- **IELTS Band Descriptors**: Tìm trên Google "IELTS Writing Band Descriptors"
- **IELTS Essay Samples**: Kaggle datasets, IELTS websites

### 8.3. NLP Tutorials

- **spaCy Course**: https://course.spacy.io/
- **NLP with Python**: https://www.nltk.org/book/

### 8.4. Datasets

- **Kaggle IELTS Essays**: Tìm "IELTS essay dataset" trên Kaggle
- **Tạo dataset riêng**: Thu thập essays từ IELTS websites, sample tests

---

## 🎯 Next Steps

1. **Setup môi trường**: Cài đặt các thư viện cần thiết
2. **Thực hành**: Viết code extract features cho từng tiêu chí
3. **Test**: Test với sample essays
4. **Iterate**: Cải thiện scoring logic dựa trên kết quả test

---

## 💡 Tips

1. **Bắt đầu đơn giản**: Implement rule-based trước, sau đó mới nghĩ đến ML
2. **Test nhiều**: Test với nhiều essays khác nhau để tìm edge cases
3. **Document**: Ghi lại các assumptions và decisions
4. **Validate**: So sánh kết quả với band scores thực tế (nếu có)

---

**Chúc bạn học tốt! 🚀**
