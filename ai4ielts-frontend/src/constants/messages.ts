/**
 * Vietnamese error messages mapped from backend error codes
 * All user-facing messages are in Vietnamese
 */

export const ERROR_MESSAGES_VI: Record<string, string> = {
  AI_SERVICE_ERROR: 'Hệ thống chấm điểm AI đang bận hoặc gặp sự cố. Vui lòng thử lại sau.',
  AI_SERVICE_UNAVAILABLE:
    'Không thể kết nối tới dịch vụ AI. Vui lòng kiểm tra kết nối hoặc liên hệ hỗ trợ.',
  AI_SERVICE_TIMEOUT: 'Yêu cầu chấm điểm mất quá nhiều thời gian. Vui lòng thử lại sau.',
  VALIDATION_ERROR: 'Dữ liệu nhập chưa hợp lệ. Vui lòng kiểm tra lại các trường.',
  UNKNOWN_ERROR: 'Đã xảy ra lỗi không xác định. Vui lòng thử lại sau.',
};

export const UI_TEXT = {
  PAGE_TITLE: 'Chấm điểm IELTS Writing Task 2',
  PAGE_SUBTITLE: 'Được hỗ trợ bởi mô hình ngôn ngữ và RAG chuyên biệt cho IELTS',
  FORM_TITLE: 'Bài viết của bạn',
  FORM_DESCRIPTION: 'Nhập đề bài và bài luận Task 2 để hệ thống chấm điểm.',
  TOPIC_LABEL: 'Đề bài',
  TOPIC_PLACEHOLDER: 'Nhập đề bài IELTS Writing Task 2...',
  ESSAY_LABEL: 'Bài luận',
  ESSAY_PLACEHOLDER: 'Nhập bài luận bằng tiếng Anh...',
  SUBMIT_BUTTON: 'Chấm điểm ngay',
  RESET_BUTTON: 'Làm lại',
  WORD_COUNT: 'Số từ',
  OVERALL_BAND: 'Overall Band',
  OVERALL_BAND_HINT: 'Dải điểm 0.0 – 9.0 (step 0.5)',
  CRITERIA_TITLE: 'Điểm theo tiêu chí',
  FEEDBACK_TITLE: 'Gợi ý cải thiện bài viết',
  FEEDBACK_EMPTY: 'Kết quả chấm điểm sẽ hiển thị tại đây sau khi bạn gửi bài.',
  FEEDBACK_PARAGRAPHS: 'Tổng quan theo đoạn',
  FEEDBACK_SUGGESTIONS: 'Gợi ý cải thiện',
  FEEDBACK_VOCABULARY: 'Cải thiện từ vựng',
  FEEDBACK_GRAMMAR: 'Cấu trúc ngữ pháp gợi ý',
  GRAMMAR_ERRORS_TITLE: 'Lỗi ngữ pháp',
  GRAMMAR_ERRORS_EMPTY: 'Không phát hiện lỗi ngữ pháp.',
  LOADING: 'Đang xử lý...',
} as const;
