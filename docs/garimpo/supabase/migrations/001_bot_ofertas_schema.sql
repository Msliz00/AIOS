create extension if not exists pg_net;

create table public.grupos (
  id bigint primary key,               -- chat_id do Telegram
  titulo text,
  tipo text,                            -- group / supergroup / channel
  papel text check (papel in ('principal','ab_teste','teste')),
  bot_admin boolean default false,
  ativo boolean default true,
  criado_em timestamptz default now(),
  atualizado_em timestamptz default now()
);

create table public.ofertas (
  id uuid primary key default gen_random_uuid(),
  status text not null default 'pendente' check (status in ('pendente','aprovada','enviada','rejeitada','erro')),
  link_origem text not null,            -- link de afiliado ML
  ml_item_id text,
  titulo text,
  imagem_url text,
  preco_de numeric(12,2),
  preco_pix numeric(12,2),
  preco_cartao numeric(12,2),
  desconto_pct int generated always as (
    case when preco_de > 0 and preco_pix is not null
      then round((preco_de - preco_pix) / preco_de * 100)::int end
  ) stored,
  cupom text,
  grupos_destino bigint[] default '{}',
  aprovada_em timestamptz,
  criado_em timestamptz default now()
);

create table public.envios (
  id bigint generated always as identity primary key,
  oferta_id uuid references public.ofertas(id) on delete cascade,
  grupo_id bigint references public.grupos(id),
  variante text check (variante in ('A','B')),
  telegram_message_id bigint,
  ok boolean,
  erro text,
  enviado_em timestamptz default now()
);

create table public.cliques (
  id bigint generated always as identity primary key,
  envio_id bigint references public.envios(id) on delete cascade,
  clicado_em timestamptz default now()
);

alter table public.grupos  enable row level security;
alter table public.ofertas enable row level security;
alter table public.envios  enable row level security;
alter table public.cliques enable row level security;
-- sem policies: acesso só via service_role (Edge Functions). Painel ganha policies quando o Auth entrar.
