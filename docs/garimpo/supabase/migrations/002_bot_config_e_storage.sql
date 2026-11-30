create table public.config (
  chave text primary key,
  valor text not null
);
alter table public.config enable row level security;
-- segredo interno para chamadas às funções de envio (lido só via service_role / postgres)
insert into public.config (chave, valor)
values ('envio_secret', encode(gen_random_bytes(24), 'hex'));

insert into storage.buckets (id, name, public)
values ('ofertas', 'ofertas', true)
on conflict (id) do nothing;
