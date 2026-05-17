create table if not exists users (
    id integer primary key autoincrement,
    username text not null unique,
    password_hash text not null,
    created_at text not null default (datetime('now', 'localtime'))
);

create table if not exists query_cache (
    id integer primary key autoincrement,
    cache_key text not null unique,
    query_text text not null,
    query_type text not null,
    result_json text not null,
    created_at text not null default (datetime('now', 'localtime')),
    expires_at integer not null
);

create table if not exists query_history (
    id integer primary key autoincrement,
    user_id integer not null,
    query_text text not null,
    query_type text not null,
    summary text not null,
    result_json text not null,
    created_at text not null default (datetime('now', 'localtime')),
    foreign key(user_id) references users(id)
);

create index if not exists idx_query_cache_key on query_cache(cache_key);
create index if not exists idx_query_history_user_time on query_history(user_id, created_at desc);
