SELECT
    flagged.*,
    date_trunc('week', answered_at) AS week,
    is_correct,
    confidence,
    topic
FROM answers
JOIN flagged USING (student_id)
LEFT JOIN question_topics USING (question_id)
WHERE answered_at >= DATE '{today}' - INTERVAL 56 DAY
  AND answered_at <  DATE '{today}'
ORDER BY student, answered_at, answer_id;
