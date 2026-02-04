/**
 * TypeScript types for scoring API contract
 * Matches ai4ielts-ai-service response structure
 */

export interface CriteriaScores {
  task_response: number;
  coherence_cohesion: number;
  lexical_resource: number;
  grammatical_range_accuracy: number;
}

export type CriterionKey =
  | 'task_response'
  | 'coherence_cohesion'
  | 'lexical_resource'
  | 'grammatical_range_accuracy';

export interface CriterionFeedback {
  criterion: CriterionKey;
  band: number;
  summary: string;
  bullets: string[];
  sub_scores?: Record<string, number>;
}

export interface FeedbackParagraph {
  paragraph_index: number;
  summary: string;
  strengths: string[];
  weaknesses: string[];
}

export interface FeedbackData {
  paragraphs: FeedbackParagraph[];
  suggestions: string[];
  vocabulary: string[];
  grammar_structures: string[];
}

export interface GrammarError {
  sentence?: string;
  error_type?: string;
  message: string;
  suggestion?: string;
  replacements?: string[];
  category?: string;
}

export interface ParagraphOverview {
  index: number;
  original_text: string;
  comments_by_criterion: Partial<Record<CriterionKey, string[]>>;
  rewrite_suggestion?: string;
}

export interface ScoreResponse {
  overall_band: number;
  scores: CriteriaScores;
  sub_scores: Record<string, unknown>;
  feedback: FeedbackData;
  grammar_errors: GrammarError[];
  // New, optional structured feedback fields (backward compatible)
  criterion_feedback?: CriterionFeedback[];
  paragraph_overview?: ParagraphOverview[];
}

export interface ApiScoreResponse {
  success: boolean;
  data: ScoreResponse | null;
  error: {
    code: number;
    message: string;
    details?: Record<string, string[]>;
  } | null;
}
