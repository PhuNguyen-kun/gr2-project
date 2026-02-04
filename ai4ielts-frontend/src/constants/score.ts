import type { CriterionKey } from '@/types/score';

/**
 * Order of criteria for display (TR, CC, LR, GRA)
 */
export const CRITERIA_KEYS: CriterionKey[] = [
  'task_response',
  'coherence_cohesion',
  'lexical_resource',
  'grammatical_range_accuracy',
];

export const CRITERIA_LABELS: Record<CriterionKey, string> = {
  task_response: 'Task Response',
  coherence_cohesion: 'Coherence & Cohesion',
  lexical_resource: 'Lexical Resource',
  grammatical_range_accuracy: 'Grammatical Range & Accuracy',
};

/** Vietnamese translation of criterion names (for display under tab title) */
export const CRITERIA_LABELS_VI: Record<CriterionKey, string> = {
  task_response: 'Phản hồi đề bài',
  coherence_cohesion: 'Mạch lạc & Liên kết',
  lexical_resource: 'Từ vựng',
  grammatical_range_accuracy: 'Ngữ pháp & Độ chính xác',
};

/** Vietnamese labels for sub_score keys (bullets / sanitize text) */
export const SUB_SCORE_LABELS_VI: Record<string, string> = {
  relevance_to_prompt: 'Liên quan đến đề bài',
  clarity_of_position: 'Rõ ràng quan điểm',
  depth_of_ideas: 'Độ sâu ý tưởng',
  appropriateness_of_format: 'Phù hợp bố cục',
  relevant_specific_examples: 'Ví dụ cụ thể',
  appropriate_word_count: 'Số từ phù hợp',
  logical_organization: 'Tổ chức logic',
  effective_introduction_conclusion: 'Mở bài & kết luận',
  supported_main_points: 'Luận điểm có hỗ trợ',
  cohesive_devices_usage: 'Từ nối & liên kết',
  paragraphing: 'Chia đoạn',
  vocabulary_range: 'Phạm vi từ vựng',
  lexical_accuracy: 'Chính xác từ vựng',
  spelling_word_formation: 'Chính tả & cấu tạo từ',
  sentence_structure_variety: 'Đa dạng cấu trúc câu',
  grammar_accuracy: 'Chính xác ngữ pháp',
  punctuation_usage: 'Dấu câu',
};

/** English labels for sub_score keys (sub-scores table only) */
export const SUB_SCORE_LABELS_EN: Record<string, string> = {
  relevance_to_prompt: 'Relevance to prompt',
  clarity_of_position: 'Clarity of position',
  depth_of_ideas: 'Depth of ideas',
  appropriateness_of_format: 'Appropriateness of format',
  relevant_specific_examples: 'Relevant & specific examples',
  appropriate_word_count: 'Appropriate word count',
  logical_organization: 'Logical organization',
  effective_introduction_conclusion: 'Effective introduction & conclusion',
  supported_main_points: 'Supported main points',
  cohesive_devices_usage: 'Cohesive devices usage',
  paragraphing: 'Paragraphing',
  vocabulary_range: 'Vocabulary range',
  lexical_accuracy: 'Lexical accuracy',
  spelling_word_formation: 'Spelling & word formation',
  sentence_structure_variety: 'Sentence structure variety',
  grammar_accuracy: 'Grammar accuracy',
  punctuation_usage: 'Punctuation usage',
};
