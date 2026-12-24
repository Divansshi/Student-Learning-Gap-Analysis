-- One row per student. Rank on "before" only; "after" is for checking.
WITH before AS (
    SELECT *,
        -- 1 = earlier half, 2 = recent half
        ntile(2) OVER (PARTITION BY student_id ORDER BY answered_at, answer_id) AS half
    FROM answers
    WHERE answered_at >= DATE '{today}' - INTERVAL 56 DAY
      AND answered_at <  DATE '{today}'
),
known AS (
    SELECT
        student_id,
        count(*)                                  AS answers_before,
        100 * avg(is_correct)                     AS pct_correct,
        100 * (avg(is_correct) FILTER (half = 2)
             - avg(is_correct) FILTER (half = 1)) AS change_in_pct,
        count(confidence)                         AS answers_with_confidence,
        coalesce(100 * avg(CASE WHEN is_correct = 0 AND confidence >= 75 THEN 1 ELSE 0 END)
            FILTER (confidence IS NOT NULL), 0)   AS pct_wrong_and_confident
    FROM before
    GROUP BY student_id
),
after AS (
    SELECT
        student_id,
        count(*)              AS answers_after,
        100 * avg(is_correct) AS pct_correct_after
    FROM answers
    WHERE answered_at >= DATE '{today}'
      AND answered_at <  DATE '{today}' + INTERVAL 28 DAY
    GROUP BY student_id
)
SELECT
    known.*,
    answers_after,
    pct_correct_after,
    CAST(pct_correct_after < 50 AS INTEGER) AS struggled
FROM known JOIN after USING (student_id)
WHERE answers_before >= 10 AND answers_after >= 5
ORDER BY student_id;
