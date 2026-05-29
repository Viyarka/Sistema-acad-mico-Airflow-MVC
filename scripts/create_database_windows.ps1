$psql = Get-ChildItem "C:\Program Files\PostgreSQL\*\bin\psql.exe" | Select-Object -First 1 -ExpandProperty FullName
& $psql -h 127.0.0.1 -U postgres -c "CREATE DATABASE bd_labo10 OWNER alumno_bd;"
