%% ?- muat_kasus("CQ2-1"), explain(classify(putih_cq2, moving_crazy_camel), B).

:- use_module(library(http/json)).

:- prolog_load_context(directory, Dir),
   assertz(folder_src(Dir)).

:- prolog_load_context(directory, Dir),
   atom_concat(Dir, '/kb.pl', Kb),
   atom_concat(Dir, '/abox.pl', Abox),
   consult(Kb),
   consult(Abox).


%% muat_kasus(+Id)
muat_kasus(Id) :-
    atom_string(Id, IdStr),
    (   cari_kasus(IdStr, Kasus)
    ->  retractall(triple(_, _, _)),
        forall(member(F, Kasus.fakta), asersi_fakta(F)),
        length(Kasus.fakta, N),
        format("Kasus ~w dimuat (~w triple). Kueri: classify(~w, ~w), harapan ~w.~n",
               [IdStr, N, Kasus.kueri.individu, Kasus.kueri.kelas, Kasus.harapan])
    ;   format("Kasus ~w tidak ditemukan di cq.json maupun tests.json.~n", [IdStr]),
        fail
    ).

%% cari_kasus(+IdStr, -Kasus)
cari_kasus(IdStr, Kasus) :-
    member(Nama, ['cq.json', 'tests.json']),
    baca_berkas_tes(Nama, Daftar),
    member(Kasus, Daftar),
    Kasus.id == IdStr,
    !.

%% baca_berkas_tes(+Nama, -Daftar)
baca_berkas_tes(Nama, Daftar) :-
    folder_src(Dir),
    atomic_list_concat([Dir, '/../test/', Nama], Path),
    exists_file(Path),
    open(Path, read, In, [encoding(utf8)]),
    json_read_dict(In, Daftar),
    close(In).

asersi_fakta([S0, P0, O0]) :-
    term_string(S, S0),
    term_string(P, P0),
    term_string(O, O0),
    assertz(triple(S, P, O)).


%% muat_abox
%  kembali ke isi abox.pl
muat_abox :-
    retractall(triple(_, _, _)),
    folder_src(Dir),
    atom_concat(Dir, '/abox.pl', Abox),
    load_files(Abox, [if(true)]),
    aggregate_all(count, triple(_, _, _), N),
    format("abox.pl dimuat ulang (~w triple).~n", [N]).


%% mulai
%  contoh kueri dan daftar kasus
mulai :-
    format("~nSistem Penalaran Camel Up~n"),
    format("Contoh kueri:~n"),
    format("  ?- muat_kasus(\"CQ2-1\").~n"),
    format("  ?- classify(putih_cq2, moving_crazy_camel).~n"),
    format("  ?- explain(classify(putih_cq2, moving_crazy_camel), B).~n"),
    format("  ?- muat_kasus(\"CQ2-2\"), why_not(classify(hitam_cq2, moving_crazy_camel), A).~n"),
    format("  ?- muat_abox.~n~n"),
    format("Daftar kasus:~n"),
    forall(member(Nama, ['cq.json', 'tests.json']), tampilkan_kasus(Nama)).

tampilkan_kasus(Nama) :-
    (   baca_berkas_tes(Nama, Daftar)
    ->  format("  ~w:~n", [Nama]),
        forall(member(K, Daftar),
               format("    ~w  classify(~w, ~w)  harapan ~w~n",
                      [K.id, K.kueri.individu, K.kueri.kelas, K.harapan]))
    ;   format("  ~w tidak ditemukan.~n", [Nama])
    ).