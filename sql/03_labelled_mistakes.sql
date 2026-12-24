-- Same rules as src/labels.py, minus "rushed" (Eedi has no timing).
SELECT
    student_id,
    question_id,
    topic,
    answered_at,
    confidence,
    CASE WHEN answered_at < DATE '{today}' THEN 'before' ELSE 'after' END AS period,
    CASE WHEN confidence >= 75 THEN 'Possible misconception' ELSE 'Knowledge gap' END AS label
FROM answers LEFT JOIN question_topics USING (question_id)
WHERE is_correct = 0
  AND confidence IS NOT NULL
  AND answered_at >= DATE '{today}' - INTERVAL 56 DAY
  AND answered_at <  DATE '{today}' + INTERVAL 28 DAY
ORDER BY student_id, answer_id;
