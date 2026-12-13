-- Item dentro de item (v1.21.0 do site). A coluna já foi criada no banco; esta parte é idempotente.
alter table public.financeiro_itens_lancamento
  add column if not exists item_pai_id bigint
  references public.financeiro_itens_lancamento(id) on delete cascade;
create index if not exists financeiro_itens_lancamento_item_pai_idx
  on public.financeiro_itens_lancamento(item_pai_id);

-- A função que Android e Windows usam para salvar passa a gravar o pai de cada item.
-- Cada item enviado pode ter "nivel" (0 = raiz), em ordem de leitura; o pai é o último
-- item gravado um nível acima. Sem "nivel" (apps antigos), tudo fica na raiz.
CREATE OR REPLACE FUNCTION public.financeiro_salvar_lancamento(p_id bigint, p_base timestamp with time zone, p_client_uuid uuid, p_dados jsonb, p_itens jsonb, p_pagamentos jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO 'public'
AS $function$
declare
  v_user uuid := auth.uid();
  v_id bigint;
  v_atual timestamptz;
  r record;
  v_nivel int;
  v_pai bigint;
  v_novo bigint;
  v_pilha bigint[] := '{}';
begin
  if v_user is null then
    raise exception 'sem sessão';
  end if;

  if p_id is null then
    select id, updated_at into v_id, v_atual
      from financeiro_lancamentos
     where user_id = v_user and client_uuid = p_client_uuid;
    if found then
      return jsonb_build_object('status', 'ok', 'id', v_id, 'updated_at', v_atual);
    end if;

    insert into financeiro_lancamentos (
      user_id, client_uuid, data_origem, data_vencimento, valor, banco,
      estabelecimento, forma, parcela, descricao, categoria, credor, devedor,
      pago)
    values (
      v_user, p_client_uuid,
      (p_dados->>'data_origem')::date, (p_dados->>'data_vencimento')::date,
      (p_dados->>'valor')::numeric, p_dados->>'banco',
      p_dados->>'estabelecimento', p_dados->>'forma', p_dados->>'parcela',
      p_dados->>'descricao', p_dados->>'categoria', p_dados->>'credor',
      p_dados->>'devedor', coalesce((p_dados->>'pago')::boolean, false))
    returning id into v_id;
  else
    select updated_at into v_atual
      from financeiro_lancamentos
     where id = p_id and user_id = v_user
       for update;
    if not found then
      return jsonb_build_object('status', 'conflito');
    end if;
    if v_atual is distinct from p_base then
      return jsonb_build_object('status', 'conflito');
    end if;

    update financeiro_lancamentos set
      data_origem = (p_dados->>'data_origem')::date,
      data_vencimento = (p_dados->>'data_vencimento')::date,
      valor = (p_dados->>'valor')::numeric,
      banco = p_dados->>'banco',
      estabelecimento = p_dados->>'estabelecimento',
      forma = p_dados->>'forma',
      parcela = p_dados->>'parcela',
      descricao = p_dados->>'descricao',
      categoria = p_dados->>'categoria',
      credor = p_dados->>'credor',
      devedor = p_dados->>'devedor',
      pago = coalesce((p_dados->>'pago')::boolean, false)
    where id = p_id and user_id = v_user;

    delete from financeiro_itens_lancamento where lancamento_id = p_id;
    delete from financeiro_pagamentos_lancamento where lancamento_id = p_id;
    v_id := p_id;
  end if;

  for r in
    select e.valor as v, e.ordem as ordem
      from jsonb_array_elements(coalesce(p_itens, '[]'::jsonb))
           with ordinality as e(valor, ordem)
     order by e.ordem
  loop
    v_nivel := greatest(coalesce((r.v->>'nivel')::int, 0), 0);
    v_nivel := least(v_nivel, coalesce(array_length(v_pilha, 1), 0));
    v_pai := case when v_nivel = 0 then null else v_pilha[v_nivel] end;

    insert into financeiro_itens_lancamento (
      user_id, lancamento_id, ordem, valor, categoria, descricao, data_original, item_pai_id)
    values (v_user, v_id, (r.ordem - 1)::int, (r.v->>'valor')::numeric,
            r.v->>'categoria', r.v->>'descricao', (r.v->>'data_original')::date, v_pai)
    returning id into v_novo;

    v_pilha := coalesce(v_pilha[1:v_nivel], '{}') || v_novo;
  end loop;

  insert into financeiro_pagamentos_lancamento (
    user_id, lancamento_id, ordem, banco, forma, valor)
  select v_user, v_id, (e.ordem - 1)::int, e.valor->>'banco', e.valor->>'forma',
         (e.valor->>'valor')::numeric
    from jsonb_array_elements(coalesce(p_pagamentos, '[]'::jsonb))
         with ordinality as e(valor, ordem);

  select updated_at into v_atual from financeiro_lancamentos where id = v_id;
  return jsonb_build_object('status', 'ok', 'id', v_id, 'updated_at', v_atual);
end;
$function$;
