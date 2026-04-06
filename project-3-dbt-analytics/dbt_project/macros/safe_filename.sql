{% macro safe_filename(path_column) %}
    regexp_replace({{ path_column }}, '^.*/', '')
{% endmacro %}
