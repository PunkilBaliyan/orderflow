# Learning Log

# SQL

# Date - 17-12-2026

**random(), setseed(0.42)**	A random number per row. setseed fixes the sequence, so every run gives the same data

**generate_series(1, 200)**	Produces the numbers 1 to 200 as rows, a for loop that makes rows

**floor(x)::int**	Round down, then convert to an integer (:: is PostgreSQL's cast)

**ARRAY['a','b','c'][i]**	A list literal. Indexes start at 1, not 0

**INSERT INTO ... SELECT ...**	Insert whatever rows a query produces

**CASE WHEN ... THEN ... END**	if / elif / else as an expression

**INTERVAL '1 day' * n, date_trunc('day', NOW())**	Date arithmetic, and "midnight today"

**CROSS JOIN**	Every row paired with every other row

**ON CONFLICT (...) DO NOTHING**	Skip a row that would break a unique constraint

**UPDATE ... SET ... FROM** (subquery)	Update using values computed by another query

**DO $$ ... $$	**A small program (variables, loops, IF) running inside the database. $$ just marks where the body starts and ends

**TRUNCATE ... RESTART IDENTITY**	Empty the tables and restart the id counters at 1

**ANALYZE**	Makes PostgreSQL collect statistics about the data
