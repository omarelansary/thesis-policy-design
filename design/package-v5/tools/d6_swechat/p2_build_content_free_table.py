import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
# derived, content-free table: ids, types, tool names, lengths and boolean flags only
con.execute(f"""
COPY (
 SELECT turn_id, session_id, repo_id, user_id, turn_number, role, turn_type, is_conversational,
        tool_name, tool_call_id, category, orchestration_kind, bash_category, agent, model, timestamp,
        is_continuation, is_first_turn, char_count, length(content) AS clen, length(tool_input_json) AS ilen,
        input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens,
        (tool_name ILIKE 'mcp\\_\\_%' ESCAPE '\\') AS is_mcp,
        (file_path IS NOT NULL AND (file_path ILIKE '%/CLAUDE.md' OR file_path ILIKE '%/AGENTS.md' OR file_path ILIKE '%/GEMINI.md' OR file_path ILIKE '%/MEMORY.md' OR file_path ILIKE '%/memory/%.md' OR file_path ILIKE 'CLAUDE.md' OR file_path ILIKE 'AGENTS.md')) AS fp_memoryfile,
        (content LIKE '%available-deferred-tools%' OR content LIKE '%deferred tools%') AS has_deferred_marker,
        (turn_type='system_injected' AND content ILIKE '%<system-reminder>%') AS sysrem,
        (content LIKE '%"input_schema"%' OR content LIKE '%"parameters"%"properties"%') AS has_schema_like,
        (content LIKE '%CLAUDE.md%' OR content LIKE '%AGENTS.md%') AS mentions_instrfile,
        (content LIKE '%MEMORY.md%') AS mentions_memory_md
 FROM '{D}/conversations.parquet'
) TO '{D}/conv_slim.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)
""")
print(con.execute(f"select count(*) from '{D}/conv_slim.parquet'").fetchone())
