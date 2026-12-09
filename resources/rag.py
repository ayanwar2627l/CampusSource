"""
Simple RAG (Retrieval-Augmented Generation) pipeline for CampusSource.
Steps:
  1. Retrieve: Find the most relevant Resources & campus rules from the database.
  2. Augment:  Combine the retrieved records into a grounded prompt.
  3. Generate: Produce a clear answer (uses Gemini API if GEMINI_API_KEY is set,
               otherwise uses a local grounded summary).
"""

import json
import math
import os
import re
import urllib.error
import urllib.request
from collections import Counter

from .models import Resource


SYNONYMS = {
    'ml': ['ai', 'data', 'science', 'pytorch', 'tensorflow', 'computer'],
    'machine': ['ai', 'data', 'science', 'pytorch', 'tensorflow'],
    'coding': ['computer', 'lab', 'workstations', 'software'],
    'programming': ['computer', 'lab', 'workstations'],
    'ios': ['mac', 'apple', 'imac'],
    'design': ['mac', 'imac', 'ui', 'ux'],
    'hardware': ['electronics', 'iot', 'arduino', 'raspberry', 'oscilloscopes'],
    'circuit': ['electronics', 'iot', 'soldering'],
    'event': ['auditorium', 'seminar', 'hall'],
    'talk': ['seminar', 'hall', 'auditorium'],
    'meeting': ['project', 'room', 'conference', 'collaborative'],
    'demo': ['project', 'room', 'smart', 'tv'],
}

CAMPUS_RULES = [
    {
        'title': 'Booking & Approval Policy',
        'text': (
            'Students can browse resources, pick a date and time, and submit a booking request. '
            'Every booking starts as Pending until an Admin approves or disapproves it. '
            'Overlapping bookings for the same resource and date are automatically blocked.'
        ),
        'resource': None,
    },
    {
        'title': 'Live Availability & Cancellation Policy',
        'text': (
            'When an approved booking is active right now, the resource shows as Unavailable until the end time. '
            'Once the end time passes, it becomes Available again automatically. '
            'Students can cancel their own pending or approved bookings anytime from My Bookings.'
        ),
        'resource': None,
    },
]


STOP_WORDS = {
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'can', 'do', 'for', 'from',
    'has', 'have', 'how', 'i', 'in', 'is', 'it', 'me', 'my', 'need', 'of', 'on',
    'or', 'people', 'right', 'now', 'seat', 'seats', 'student', 'students',
    'the', 'to', 'we', 'what', 'where', 'which', 'who', 'with',
}


def _tokenize(text):
    """Split text into meaningful lowercase words and expand campus synonyms."""
    words = [w for w in re.findall(r'[a-z0-9]+', text.lower()) if w not in STOP_WORDS]
    expanded = list(words)
    for w in words:
        expanded.extend(SYNONYMS.get(w, []))
    return expanded


def _cosine_similarity(tokens_a, tokens_b):
    """Compute cosine similarity between two token lists."""
    counts_a = Counter(tokens_a)
    counts_b = Counter(tokens_b)
    common = set(counts_a) & set(counts_b)
    if not common:
        return 0.0
    dot = sum(counts_a[w] * counts_b[w] for w in common)
    mag_a = math.sqrt(sum(v * v for v in counts_a.values()))
    mag_b = math.sqrt(sum(v * v for v in counts_b.values()))
    return dot / (mag_a * mag_b) if mag_a and mag_b else 0.0


def build_documents():
    """Load live Resource rows and campus rules as searchable text documents."""
    docs = []
    for r in Resource.objects.all():
        active = r.current_active_booking()
        if not r.is_available:
            status_text = 'Unavailable (disabled by Admin)'
        elif active:
            status_text = f"Unavailable until {active.end_time.strftime('%H:%M')}"
        else:
            status_text = 'Available right now'

        search_text = f"{r.name} {r.get_resource_type_display()} {r.location} {r.description}"
        text = (
            f"{r.name}. Type: {r.get_resource_type_display()}. "
            f"Location: {r.location}. Capacity: {r.capacity} seats. "
            f"Status: {status_text}. Details: {r.description}"
        )
        docs.append({
            'title': r.name,
            'text': text,
            'search_text': search_text,
            'status': status_text,
            'resource': r,
        })

    for rule in CAMPUS_RULES:
        docs.append({**rule, 'search_text': f"{rule['title']} {rule['text']}"})
    return docs


def retrieve_relevant_docs(query, top_k=3):
    """Step 1 (Retrieve): Rank documents by similarity and enforce capacity constraints."""
    docs = build_documents()
    query_tokens = _tokenize(query)

    # Detect requested seat capacity (e.g., "for 50 students")
    numbers = [int(n) for n in re.findall(r'\b\d+\b', query)]
    min_capacity = max(numbers) if numbers else None

    scored = []
    for doc in docs:
        resource = doc['resource']
        if min_capacity is not None:
            # Exclude rules and under-capacity resources when user specifies a headcount
            if resource is None or resource.capacity < min_capacity:
                continue

        score = _cosine_similarity(query_tokens, _tokenize(doc['search_text']))
        if score > 0:
            scored.append((score, doc))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def build_augmented_prompt(query, docs):
    """Step 2 (Augment): Combine retrieved database facts with the user's question."""
    context_lines = [f"- {d['text']}" for d in docs]
    context_block = '\n'.join(context_lines) if context_lines else 'No matching records found.'
    return (
        "You are the CampusSource Assistant. Answer the student's question using ONLY "
        "the campus database records and rules below. Mention location, capacity, and availability.\n\n"
        f"Retrieved Context:\n{context_block}\n\n"
        f"Student Question: {query}\n"
        "Answer:"
    )


def _call_gemini(prompt, api_key):
    """Optional Step 3 (Generate via Gemini): Call Gemini REST API if key is configured."""
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = json.dumps({'contents': [{'parts': [{'text': prompt}]}]}).encode('utf-8')
    req = urllib.request.Request(
        url,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    return data['candidates'][0]['content']['parts'][0]['text'].strip()


def generate_answer(query, docs, prompt):
    """Step 3 (Generate): Use Gemini if GEMINI_API_KEY is set, else grounded local summary."""
    if not docs:
        return (
            "I couldn't find any matching campus resources or rules for that question. "
            "Try asking about labs, auditoriums, seminar halls, capacity, or booking rules.",
            'Local Grounded RAG',
        )

    api_key = os.environ.get('GEMINI_API_KEY', '').strip()
    if api_key:
        try:
            return _call_gemini(prompt, api_key), 'Gemini LLM + RAG'
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError):
            pass  # Fall back cleanly to local grounded response

    resource_docs = [d for d in docs if d['resource'] is not None]
    rule_docs = [d for d in docs if d['resource'] is None]

    parts = []
    if resource_docs:
        parts.append('Based on the CampusSource database, here are the best matches:')
        for d in resource_docs:
            r = d['resource']
            parts.append(
                f"• {r.name} ({r.get_resource_type_display()}) — {r.location}, "
                f"Capacity: {r.capacity} seats, Status: {d['status']}."
            )
    if rule_docs:
        for d in rule_docs:
            parts.append(f"• {d['title']}: {d['text']}")

    return '\n'.join(parts), 'Local Grounded RAG'


def run_rag_pipeline(query):
    """Run Retrieve -> Augment -> Generate for a student's natural-language query."""
    docs = retrieve_relevant_docs(query)
    prompt = build_augmented_prompt(query, docs)
    answer, mode = generate_answer(query, docs, prompt)
    return {
        'query': query,
        'answer': answer,
        'sources': docs,
        'augmented_prompt': prompt,
        'mode': mode,
    }
