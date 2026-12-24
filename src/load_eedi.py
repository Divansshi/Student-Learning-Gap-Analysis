import duckdb

from paths import DATABASE, RAW, SQL


def main():
    with duckdb.connect(DATABASE) as db:
        db.execute((SQL / "01_load.sql").read_text().format(raw=RAW))
        answers, students, scored = db.execute(
            "SELECT count(*), count(DISTINCT student_id), count(confidence) FROM answers"
        ).fetchone()
    print(f"{answers:,} answers from {students:,} students, {scored / answers:.1%} with a confidence score")


if __name__ == "__main__":
    main()
