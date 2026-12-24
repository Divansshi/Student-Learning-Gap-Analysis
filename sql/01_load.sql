CREATE OR REPLACE TABLE answers AS
SELECT
    t.UserId        AS student_id,
    t.QuestionId    AS question_id,
    t.AnswerId      AS answer_id,
    t.IsCorrect     AS is_correct,      -- 1 = right, 0 = wrong
    m.DateAnswered  AS answered_at,
    m.Confidence    AS confidence       -- 0 to 100, often blank
FROM read_csv('{raw}/train_task_1_2.csv') AS t
JOIN read_csv('{raw}/answer_metadata_task_1_2.csv') AS m USING (AnswerId);

CREATE OR REPLACE TABLE subjects AS
SELECT SubjectId AS subject_id, Name AS topic, Level AS level
FROM read_csv('{raw}/subject_metadata.csv');

-- Topics go from broad to narrow. Level 2 is about right, e.g. "Fractions".
-- If a question has more than one, keep the lowest id.
CREATE OR REPLACE TABLE question_topics AS
WITH pairs AS (
    SELECT QuestionId AS question_id,
           unnest(from_json(SubjectId, '["BIGINT"]')) AS subject_id
    FROM read_csv('{raw}/question_metadata_task_1_2.csv')
)
SELECT question_id, min_by(topic, subject_id) AS topic
FROM pairs JOIN subjects USING (subject_id)
WHERE level = 2
GROUP BY question_id;
