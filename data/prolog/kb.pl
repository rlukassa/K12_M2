%% ===== HEADER =====
%% triple dynamic supaya bisa ditambah dari luar (assertz)

:- dynamic triple/3.
:- multifile triple/3.
:- discontiguous aturan/3.


%% ===== KELAS =====

% Kelas Ontologi
kelas(betting_space).
kelas(betting_ticket).
kelas(bonus_tile).
kelas(bonus_tile_owner).
kelas(camel).
kelas(camel_unit).
kelas(carried_racing_camel).
kelas(carrying_crazy_camel).
kelas(color).
kelas(conviction_player).
kelas(correct_guess_card).
kelas(crazy_camel).
kelas(crazy_camel_on_crazy).
kelas(crazy_carried_last_camel).
kelas(crazy_color).
kelas(current_leg_finish_card).
kelas(die).
kelas(finish_card).
kelas(first_place_racing_camel).
kelas(first_place_ticket).
kelas(game).
kelas(grey_die).
kelas(large_camel_unit).
kelas(last_place_racing_camel).
kelas(leg).
kelas(low_rank_ticket).
kelas(overall_bettor_this_leg).
kelas(overall_loser_space).
kelas(overall_winner_space).
kelas(player).
kelas(pyramid).
kelas(pyramid_ticket).
kelas(racing_camel).
kelas(racing_color).
kelas(racing_die).
kelas(space).
kelas(space_after_cheering_tile).
kelas(space_before_booing_tile).
kelas(spectator_tile).
kelas(tile_booing).
kelas(tile_cheering).

% Kelas baru dari daftar aturan
kelas(booing_pushed_camel).
kelas(broke_player).
kelas(can_place_finish_card).
kelas(cheering_pushed_camel).
kelas(finished_game).
kelas(game_winner).
kelas(moving_camel).
kelas(moving_crazy_camel).
kelas(overall_winner_camel).
kelas(penalty_card).
kelas(payout_1_card).
kelas(payout_2_card).
kelas(payout_3_card).
kelas(payout_5_card).
kelas(payout_8_card).
kelas(profitable_leg_player).
kelas(stacked_below).
kelas(stacked_on_top).
kelas(tile_reward_receiver).


%% ===== FAKTA STATIK =====

bayaran_akhir(1, 8).
bayaran_akhir(2, 5).
bayaran_akhir(3, 3).
bayaran_akhir(4, 2).


%% ===== ATURAN DOMAIN =====
%% aturan(Id, Kepala, Badan)

%% HIERARKI KELAS

% camel = racing camel atau crazy camel
aturan(r1, camel(X), racing_camel(X)).
aturan(r1, camel(X), crazy_camel(X)).

% warna racing dan crazy
aturan(r1, racing_color(X), member(X, [biru, kuning, hijau, merah, ungu])).
aturan(r1, crazy_color(X),  member(X, [hitam, putih])).

aturan(r1, color(X), racing_color(X)).
aturan(r1, color(X), crazy_color(X)).

% last place dan crazy carried last termasuk racing camel
aturan(r15, racing_camel(X), last_place_racing_camel(X)).
aturan(r15, last_place_racing_camel(X), crazy_carried_last_camel(X)).

% dadu
aturan(r3, die(X), racing_die(X)).
aturan(r3, die(X), grey_die(X)).

% spectator tile
aturan(r17, spectator_tile(X), tile_cheering(X)).
aturan(r18, spectator_tile(X), tile_booing(X)).

% tempat taruhan overall
aturan(r20, betting_space(X), overall_winner_space(X)).
aturan(r20, betting_space(X), overall_loser_space(X)).


%% PROPERTI SEBAGAI PREDIKAT
%% properti yang punya subproperti/invers/transitif
%% di badan aturan pakai predikat ini, bukan triple langsung

%% directly_on/2
%% D23: racingDirectlyOn ⊑ directlyOn

aturan(r5,  directly_on(X, Y), triple(X, directly_on, Y)).
aturan(r13, directly_on(X, Y), triple(X, racing_directly_on, Y)).

%% on_top_of/2
%% D4: Trans(onTopOf)
%% D4: directlyOn ⊑ onTopOf

aturan(r5, on_top_of(X, Y), directly_on(X, Y)).
aturan(r5, on_top_of(X, Z), (directly_on(X, Y), on_top_of(Y, Z))).

%% carries/2
%% D5: carries ≡ onTopOf⁻

aturan(r6, carries(X, Y), on_top_of(Y, X)).

%% located_on/2
%% racing_on termasuk located_on
%% unta di tumpukan ikut petak unta di bawahnya

aturan(r5,  located_on(X, S), triple(X, located_on, S)).
aturan(r12, located_on(X, S), triple(X, racing_on, S)).
aturan(r5,  located_on(X, S), (directly_on(X, Y), located_on(Y, S))).

%% has_racer/2
%% kebalikan racing_on

aturan(r12, has_racer(S, X), triple(X, racing_on, S)).

%% prev_space/2
%% kebalikan next_space

aturan(r17, prev_space(S, P), triple(P, next_space, S)).

%% space_before/2
%% D22: nextSpace ⊑ spaceBefore
%% D22: Trans(spaceBefore)

aturan(r12, space_before(A, B), triple(A, next_space, B)).
aturan(r12, space_before(A, B), (triple(A, next_space, C), space_before(C, B))).

%% ranked_ahead_of/2
%% D21: Trans(rankedAheadOf)
%% D22: racingOn ∘ spaceBefore ∘ racingOn⁻ ⊑ rankedBehind
%% D23: racingDirectlyOn ⊑ rankedAheadOf

% beda petak
aturan(r12, ranked_ahead_of(X, Y),
       (triple(Y, racing_on, S1), space_before(S1, S2), triple(X, racing_on, S2))).

% satu tumpukan
aturan(r13, ranked_ahead_of(X, Y), triple(X, racing_directly_on, Y)).

% transitif lewat petak
aturan(r12, ranked_ahead_of(X, Y),
       (triple(Z, racing_on, S1), space_before(S1, S2), triple(X, racing_on, S2),
        ranked_ahead_of(Z, Y))).

% transitif lewat tumpukan
aturan(r12, ranked_ahead_of(X, Y),
       (triple(X, racing_directly_on, Z), ranked_ahead_of(Z, Y))).

%% ranked_behind/2
%% D21: rankedAheadOf ≡ rankedBehind⁻

aturan(r12, ranked_behind(X, Y), ranked_ahead_of(Y, X)).

%% is_winner_of/2
%% D19: isWinnerOf ≡ hasWinner⁻

aturan(r26, is_winner_of(X, G), triple(G, has_winner, X)).

%% has_tile/2, owned_by/2, has_color/2

aturan(r16, has_tile(S, T), triple(S, has_tile, T)).

aturan(r33, owned_by(T, P), triple(T, owned_by, P)).

aturan(r4, has_color(X, C), triple(X, has_color, C)).


%% KELAS ONTOLOGI

%% carried_racing_camel
%% D7: CarriedRacingCamel ≡ RacingCamel ⊓ ∃onTopOf.CrazyCamel

aturan(r6, carried_racing_camel(X),
       (racing_camel(X),
        on_top_of(X, Y),
        crazy_camel(Y))).

%% carrying_crazy_camel
%% D6: CarryingCrazyCamel ≡ CrazyCamel ⊓ ∃carries.RacingCamel

aturan(r10, carrying_crazy_camel(X),
       (crazy_camel(X),
        carries(X, Y),
        racing_camel(Y))).

%% crazy_camel_on_crazy
%% D8: CrazyCamelOnCrazy ≡ CrazyCamel ⊓ ∃directlyOn.CrazyCamel

aturan(r11, crazy_camel_on_crazy(X),
       (crazy_camel(X), directly_on(X, Y), crazy_camel(Y))).

%% crazy_carried_last_camel
%% D20: CrazyCarriedLastCamel ≡ RacingCamel ⊓ ∃onTopOf.(CrazyCamel ⊓ ∃hasCrossedFinish.{true})

aturan(r15, crazy_carried_last_camel(X),
       (racing_camel(X),
        on_top_of(X, Y),
        crazy_camel(Y),
        triple(Y, has_crossed_finish, true))).

%% last_place_racing_camel
%% tidak di depan siapa pun
%% kalau ada crazy carried last camel, cuma dia yang paling belakang (R15)

aturan(r15, last_place_racing_camel(X),
       (racing_camel(X),
        \+ crazy_carried_last_camel(_),
        \+ ranked_ahead_of(X, _))).

%% large_camel_unit
%% D9: LargeCamelUnit ≡ CamelUnit ⊓ ≥3 hasMember.Camel

aturan(r33, large_camel_unit(X),
       (camel_unit(X),
        semua(M, (triple(X, has_member, M), camel(M)), L),
        sort(L, Anggota),
        length(Anggota, N),
        N >= 3)).

%% first_place_racing_camel
%% D10: FirstPlaceRacingCamel ≡ RacingCamel ⊓ ∃legRank.{1}
%% dari leg_rank, bukan posisi

aturan(r21, first_place_racing_camel(X),
       (racing_camel(X),
        triple(X, leg_rank, 1))).

%% first_place_ticket
%% D10: FirstPlaceTicket ≡ BettingTicket ⊓ ∃forCamel.FirstPlaceRacingCamel

aturan(r21, first_place_ticket(T),
       (betting_ticket(T),
        triple(T, for_camel, C),
        first_place_racing_camel(C))).

%% conviction_player
%% D11: ConvictionPlayer ≡ Player ⊓ ≥2 holdsTicket.FirstPlaceTicket

aturan(r34, conviction_player(P),
       (player(P),
        semua(T, (triple(P, holds_ticket, T), first_place_ticket(T)), L),
        length(L, N),
        N >= 2)).

%% current_leg_finish_card
%% D12: CurrentLegFinishCard ≡ FinishCard ⊓ ∃placedInLeg.{Leg_Sekarang}

aturan(r20, current_leg_finish_card(C),
       (finish_card(C),
        triple(C, placed_in_leg, leg_sekarang))).

%% overall_bettor_this_leg
%% D12: OverallBettorThisLeg ≡ Player ⊓ ≥1 placedCard.CurrentLegFinishCard

aturan(r35, overall_bettor_this_leg(P),
       (player(P),
        triple(P, placed_card, C),
        current_leg_finish_card(C))).

%% low_rank_ticket
%% D24: LowRankTicket ≡ BettingTicket ⊓ ∃forCamel.(RacingCamel ⊓ ∃legRank.integer[≥3, ≤5])

aturan(r23, low_rank_ticket(T),
       (betting_ticket(T),
        triple(T, for_camel, C),
        racing_camel(C),
        triple(C, leg_rank, R),
        R >= 3,
        R =< 5)).

%% correct_guess_card
%% D25: CorrectGuessCard ≡ FinishCard ⊓ ∃placedOn.OverallWinnerSpace ⊓ ∃guesses.(∃isWinnerOf.Game)

aturan(r27, correct_guess_card(Card),
       (finish_card(Card),
        triple(Card, placed_on, BSpace),
        overall_winner_space(BSpace),
        triple(Card, guesses, C),
        is_winner_of(C, _))).

% R30: overall loser, tebakan unta paling belakang
aturan(r30, correct_guess_card(Card),
       (finish_card(Card),
        triple(Card, placed_on, BSpace),
        overall_loser_space(BSpace),
        triple(Card, guesses, C),
        finished_game(_),
        last_place_racing_camel(C))).

%% bonus_tile
%% D29: BonusTile ≡ SpectatorTile ⊓ ∃hasTile⁻.(Space ⊓ ∃locatedOn⁻.LargeCamelUnit)

aturan(r16, bonus_tile(T),
       (spectator_tile(T),
        triple(S, has_tile, T),
        located_on(U, S),
        large_camel_unit(U))).

%% bonus_tile_owner
%% D30: BonusTileOwner ≡ Player ⊓ ∃ownedBy⁻.BonusTile

aturan(r33, bonus_tile_owner(P),
       (player(P),
        triple(T, owned_by, P),
        bonus_tile(T))).

%% space_before_booing_tile
%% D26: SpaceBeforeBooingTile ≡ Space ⊓ ∃nextSpace.(Space ⊓ ∃hasTile.TileBooing)

aturan(r18, space_before_booing_tile(S),
       (space(S),
        triple(S, next_space, S2),
        triple(S2, has_tile, T),
        tile_booing(T))).

%% space_after_cheering_tile
%% D27: SpaceAfterCheeringTile ≡ Space ⊓ ∃prevSpace.(Space ⊓ ∃hasTile.TileCheering)

aturan(r17, space_after_cheering_tile(S),
       (space(S),
        prev_space(S, P),
        triple(P, has_tile, T),
        tile_cheering(T))).

%% pyramid_ticket
%% kelas primitif, cukup dari rdf_type


%% PREDIKAT NON-OWL

%% steps_forward(S0, N, S)
%% maju N petak lewat next_space (R4)

aturan(r4, steps_forward(S, 0, S), true).
aturan(r4, steps_forward(S0, N, S),
       (N > 0,
        triple(S0, next_space, S1),
        N1 is N - 1,
        steps_forward(S1, N1, S))).

%% steps_backward(S0, N, S)
%% mundur N petak lewat prev_space, buat crazy camel (R9)

aturan(r9, steps_backward(S, 0, S), true).
aturan(r9, steps_backward(S0, N, S),
       (N > 0,
        prev_space(S0, S1),
        N1 is N - 1,
        steps_backward(S1, N1, S))).

%% die_moved_camel/1
%% unta yang langsung digerakkan dadu

% racing camel yang warna dadunya keluar
aturan(r4, die_moved_camel(X),
       (racing_camel(X),
        triple(X, has_color, C),
        triple(D, rdf_type, racing_die),
        triple(D, for_color, C),
        triple(D, die_value, _))).

% crazy camel yang digerakkan grey die
aturan(r9, die_moved_camel(X),
       moving_crazy_camel(X)).

%% stops_on(X, S)
%% petak tempat X berhenti, sebelum efek tile

% berhenti langsung dari skenario (landed_on)
aturan(r4, stops_on(X, S),
       triple(X, landed_on, S)).

% racing camel maju sesuai dadu
aturan(r4, stops_on(X, S),
       (die_moved_camel(X),
        racing_camel(X),
        located_on(X, S0),
        triple(D, rdf_type, racing_die),
        triple(D, for_color, C),
        triple(X, has_color, C),
        triple(D, die_value, N),
        steps_forward(S0, N, S))).

% crazy camel mundur sesuai grey die
% warna tidak dicek, di R10/R11 yang jalan bisa beda warna
aturan(r9, stops_on(X, S),
       (die_moved_camel(X),
        crazy_camel(X),
        located_on(X, S0),
        triple(D, rdf_type, grey_die),
        triple(D, die_value, N),
        steps_backward(S0, N, S))).

%% pushed_to(X, S2)
%% petak tujuan setelah efek tile
%% crazy camel arahnya kebalik

% racing camel, cheering: maju 1
aturan(r17, pushed_to(X, S2),
       (\+ crazy_camel(X),
        cheering_pushed_camel(X),
        stops_on(X, S),
        triple(S, has_tile, T),
        tile_cheering(T),
        triple(S, next_space, S2))).

% racing camel, booing: mundur 1
aturan(r18, pushed_to(X, S2),
       (\+ crazy_camel(X),
        booing_pushed_camel(X),
        stops_on(X, S),
        triple(S, has_tile, T),
        tile_booing(T),
        prev_space(S, S2))).

% crazy camel, cheering: mundur 1
aturan(r17, pushed_to(X, S2),
       (crazy_camel(X),
        cheering_pushed_camel(X),
        stops_on(X, S),
        triple(S, has_tile, T),
        tile_cheering(T),
        prev_space(S, S2))).

% crazy camel, booing: maju 1
aturan(r18, pushed_to(X, S2),
       (crazy_camel(X),
        booing_pushed_camel(X),
        stops_on(X, S),
        triple(S, has_tile, T),
        tile_booing(T),
        triple(S, next_space, S2))).

%% occupied_by_other(S, X)
%% ada unta/unit lain di S yang tidak sedang bergerak

aturan(r5, occupied_by_other(S, X),
       (located_on(Y, S),
        Y \= X,
        \+ moving_camel(Y))).

%% sole_carrier/1
%% satu-satunya crazy camel yang membawa racing camel (R10)
%% sort buat buang pembawa yang sama (putih bawa merah dan kuning)

aturan(r10, sole_carrier(Z),
       (crazy_camel(Z),
        carries(Z, W),
        racing_camel(W),
        semua(C, (crazy_camel(C), carries(C, V), racing_camel(V)), L),
        sort(L, Pembawa),
        length(Pembawa, 1))).

%% ticket_earning(T, V)
%% nilai satu tiket saat leg scoring

% peringkat 1: sesuai ticket_value
aturan(r21, ticket_earning(T, V),
       (first_place_ticket(T),
        triple(T, ticket_value, V))).

% peringkat 2: 1
aturan(r22, ticket_earning(T, 1),
       (betting_ticket(T),
        triple(T, for_camel, C),
        racing_camel(C),
        triple(C, leg_rank, 2))).

% peringkat 3 sampai 5: -1
aturan(r23, ticket_earning(T, -1),
       low_rank_ticket(T)).

% pyramid ticket: 1
aturan(r24, ticket_earning(T, 1),
       pyramid_ticket(T)).

%% conviction_bonus(P, B)
%% bonus 2 kalau conviction player, selain itu 0

aturan(r34, conviction_bonus(P, 2),
       conviction_player(P)).

aturan(r34, conviction_bonus(P, 0),
       (player(P),
        \+ conviction_player(P))).

%% leg_earning(P, E)
%% total nilai tiket + bonus

aturan(r25, leg_earning(P, E),
       (player(P),
        semua(V, (triple(P, holds_ticket, T), ticket_earning(T, V)), Vs),
        sum_list(Vs, TotalTiket),
        conviction_bonus(P, Bonus),
        E is TotalTiket + Bonus)).

%% payout_for_rank(K, V)
%% bayaran kartu benar ke-K

aturan(r28, payout_for_rank(K, V),
       (K =< 4,
        bayaran_akhir(K, V))).

aturan(r28, payout_for_rank(K, 1),
       K >= 5).

%% payout_value(C, V)
%% K = 1 + banyak kartu benar sebelum C di tempat taruhan yang sama

aturan(r28, payout_value(C, V),
       (correct_guess_card(C),
        triple(C, placed_on, BSpace),
        triple(C, placement_order, OrderC),
        semua(C2, (correct_guess_card(C2),
                   triple(C2, placed_on, BSpace),
                   triple(C2, placement_order, Order2),
                   Order2 < OrderC), Earlier),
        length(Earlier, NEarlier),
        K is NEarlier + 1,
        payout_for_rank(K, V))).


%% KELAS BARU

%% moving_crazy_camel
%% urutan: R10 dulu, lalu R11, sisanya R8

% R8: warna sesuai grey die
aturan(r8, moving_crazy_camel(X),
       (crazy_camel(X),
        triple(X, has_color, C),
        triple(D, rdf_type, grey_die),
        triple(D, for_color, C),
        triple(D, die_value, _),
        \+ sole_carrier(_),
        \+ crazy_camel_on_crazy(_))).

% R10: satu-satunya pembawa racing camel
aturan(r10, moving_crazy_camel(X),
       (triple(D, rdf_type, grey_die),
        triple(D, die_value, _),
        sole_carrier(X))).

% R11: crazy camel di atas crazy camel
aturan(r11, moving_crazy_camel(X),
       (triple(D, rdf_type, grey_die),
        triple(D, die_value, _),
        \+ sole_carrier(_),
        crazy_camel_on_crazy(X))).

%% moving_camel
%% digerakkan dadu, atau ada di atas unta yang digerakkan dadu

aturan(r6, moving_camel(X),
       die_moved_camel(X)).

aturan(r6, moving_camel(X),
       (on_top_of(X, Y),
        die_moved_camel(Y))).

%% cheering_pushed_camel
%% berhenti di petak bertile cheering

aturan(r17, cheering_pushed_camel(X),
       (stops_on(X, S),
        triple(S, has_tile, T),
        tile_cheering(T))).

%% booing_pushed_camel
%% berhenti di petak bertile booing

aturan(r18, booing_pushed_camel(X),
       (stops_on(X, S),
        triple(S, has_tile, T),
        tile_booing(T))).

%% stacked_on_top
%% naik ke atas unit lain

% R7: petak tanpa tile yang sudah ada unta
aturan(r7, stacked_on_top(X),
       (stops_on(X, S),
        \+ triple(S, has_tile, _),
        occupied_by_other(S, X))).

% R17: kena cheering, petak tujuan sudah ada unta
aturan(r17, stacked_on_top(X),
       (cheering_pushed_camel(X),
        pushed_to(X, S2),
        occupied_by_other(S2, X))).

%% stacked_below
%% R18: kena booing, ditaruh di bawah unta di petak tujuan

aturan(r18, stacked_below(X),
       (booing_pushed_camel(X),
        pushed_to(X, S2),
        occupied_by_other(S2, X))).

%% tile_reward_receiver
%% pemilik tile di petak tempat unit berhenti, dapat 1 EP

aturan(r16, tile_reward_receiver(X),
       (player(X),
        triple(T, owned_by, X),
        spectator_tile(T),
        triple(S, has_tile, T),
        stops_on(_, S))).

%% overall_winner_camel
%% racing camel paling depan, bukan crazy carried last camel

aturan(r12, overall_winner_camel(X),
       (racing_camel(X),
        \+ crazy_carried_last_camel(X),
        \+ ranked_ahead_of(_, X))).

%% finished_game
%% ada unta yang sudah lewat finish

aturan(r26, finished_game(X),
       (game(X),
        triple(_, has_crossed_finish, true))).

%% profitable_leg_player
%% perolehan leg positif

aturan(r25, profitable_leg_player(X),
       (player(X),
        leg_earning(X, E),
        E > 0)).

%% broke_player
%% uang + perolehan leg <= 0

aturan(r32, broke_player(X),
       (player(X),
        triple(X, money, M),
        leg_earning(X, E),
        M + E =< 0)).

%% can_place_finish_card
%% belum menaruh finish card di leg ini

aturan(r35, can_place_finish_card(X),
       (player(X),
        \+ overall_bettor_this_leg(X))).

%% game_winner
%% uang paling banyak, seri tetap menang

aturan(r31, game_winner(X),
       (player(X),
        triple(X, money, M),
        \+ (player(Y), Y \= X, triple(Y, money, M2), M2 > M))).

%% payout_N_card

aturan(r28, payout_8_card(X), payout_value(X, 8)).
aturan(r28, payout_5_card(X), payout_value(X, 5)).
aturan(r28, payout_3_card(X), payout_value(X, 3)).
aturan(r28, payout_2_card(X), payout_value(X, 2)).
aturan(r28, payout_1_card(X), payout_value(X, 1)).

%% penalty_card

% R29: overall winner, tebakan salah
aturan(r29, penalty_card(X),
       (finish_card(X),
        triple(X, placed_on, BSpace),
        overall_winner_space(BSpace),
        triple(X, guesses, Y),
        triple(G, rdf_type, game),
        triple(G, has_winner, W),
        Y \= W)).

% R30: overall loser, tebakan bukan unta paling belakang
aturan(r30, penalty_card(X),
       (finish_card(X),
        triple(X, placed_on, BSpace),
        overall_loser_space(BSpace),
        triple(X, guesses, Y),
        finished_game(_),
        \+ last_place_racing_camel(Y))).


%% ===== PEMBANTU: semua/3 =====

%% semua(+Template, +Goal, -List)
%  findall, tapi Goal dibuktikan lewat meta-interpreter
%  hasil yang sama persis cuma dihitung sekali
semua(T, G, L) :-
    semua_mi(T, G, [], 0, L).

semua_mi(T, G, Leluhur, D, L) :-
    findall(T, distinct(T-G, mi(G, Leluhur, D, _)), L).


%% ===== META-INTERPRETER =====

batas_kedalaman(200).

%% prove(+Goal)
prove(G) :-
    mi(G, [], 0, _).

%% prove(+Goal, -Bukti)
%  satu goal jadi satu simpul, konjungsi jadi daftar
prove(G, Bukti) :-
    mi(G, [], 0, Bs),
    (   Bs = [B] -> Bukti = B ; Bukti = Bs ).

%% mi(+Goal, +Leluhur, +Kedalaman, -DaftarBukti)
%  Leluhur buat deteksi siklus
mi(true, _, _, []) :- !.
mi((A, B), Leluhur, D, Bukti) :- !,
    mi(A, Leluhur, D, BA),
    mi(B, Leluhur, D, BB),
    append(BA, BB, Bukti).
mi(\+ G, Leluhur, D, [tidak(G)]) :- !,
    \+ mi(G, Leluhur, D, _).
mi(triple(S, P, O), _, _, [fakta(triple(S, P, O))]) :- !,
    triple(S, P, O).
mi(semua(T, G, L), Leluhur, D, [fakta(semua(T, G, L))]) :- !,
    semua_mi(T, G, Leluhur, D, L).
mi(G, Leluhur, _, _) :-                 % siklus
    member(A, Leluhur),
    A =@= G, !,
    fail.
mi(_, _, D, _) :-                       % batas kedalaman
    batas_kedalaman(Maks),
    D >= Maks, !,
    fail.
mi(G, _, _, [fakta(triple(X, rdf_type, K))]) :-
    goal_kelas(G, K, X),
    triple(X, rdf_type, K).
mi(G, Leluhur, D, [bukti(Id, G, Sub)]) :-
    aturan(Id, G, Badan),
    D1 is D + 1,
    mi(Badan, [G | Leluhur], D1, Sub).
mi(G, _, _, [fakta(G)]) :-              % bawaan, fakta statik
    \+ goal_kelas(G, _, _),
    \+ predikat_domain(G),
    panggil(G).

%% goal_kelas(+G, -K, -X): G = K(X) dan K ada di kelas/1
goal_kelas(G, K, X) :-
    compound(G),
    functor(G, K, 1),
    kelas(K),
    arg(1, G, X).

%% predikat_domain(+G): ada aturan/3 dengan kepala yang sama
predikat_domain(G) :-
    functor(G, N, A),
    functor(H, N, A),
    aturan(_, H, _), !.

%% panggil(+G): predikat tidak dikenal dianggap gagal + warning
panggil(G) :-
    functor(G, N, A),
    catch(call(G),
          error(existence_error(procedure, N/A), _),
          ( print_message(warning, format("predikat ~w tidak dikenal, dianggap gagal", [N/A])),
            fail )).


%% ===== KONTRAK: classify, explain, why_not =====

%% classify(?Individu, ?Kelas)
%  kalau Kelas kosong, coba semua kelas/1
classify(I, K) :-
    (   var(K) -> kelas(K) ; true ),
    atom(K),
    G =.. [K, I],
    dikenal(G),
    (   ground(I) -> once(prove(G)) ; distinct(I, prove(G)) ).

dikenal(G) :- goal_kelas(G, _, _), !.
dikenal(G) :- predikat_domain(G).

%% explain(+classify(Individu, Kelas), -Bukti)
%  bukti pertama saja
explain(classify(I, K), Bukti) :-
    classify(I, K),
    G =.. [K, I],
    once(prove(G, Bukti)).

%% why_not(+classify(Individu, Kelas), -Alasan)
%  [] kalau classify berhasil
%  kalau gagal, gagal(Id, Goal) untuk tiap klausa yang kepalanya cocok
why_not(classify(I, K), Alasan) :-
    atom(K),
    G =.. [K, I],
    (   classify(I, K)
    ->  Alasan = []
    ;   findall(gagal(Id, Gagal),
                ( aturan(Id, G, Badan), titik_gagal(G, Badan, Gagal) ),
                Alasan)
    ).

%% titik_gagal(+Kepala, +Badan, -Gagal)
%  goal yang gagal di jalur paling jauh
titik_gagal(H, Badan, Gagal) :-
    rata(Badan, Goals),
    findall(N-G0, jalur(Goals, H, 0, N, G0), Semua),
    Semua \== [],
    aggregate_all(max(N), member(N-_, Semua), Maks),
    memberchk(Maks-Gagal, Semua).

%% jalur(+Goals, +Kepala, +N, -NGagal, -Gagal)
%  buktikan goal satu per satu, catat di mana berhenti
jalur([G | Gs], H, N, NGagal, Gagal) :-
    (   \+ mi(G, [H], 1, _)
    ->  NGagal = N,
        Gagal = G
    ;   mi(G, [H], 1, _),
        N1 is N + 1,
        jalur(Gs, H, N1, NGagal, Gagal)
    ).

%% rata(+Badan, -Goals): konjungsi jadi list
rata(true, []) :- !.
rata((A, B), L) :- !,
    rata(A, LA),
    rata(B, LB),
    append(LA, LB, L).
rata(G, [G]).


%% tampilan explain/why_not di toplevel
%  Bukti/Alasan dicetak bertingkat, isinya tetap sama
:- multifile portray/1.

portray(T) :-
    hasil_kontrak(T),
    line_position(user_output, Kolom),
    print_term(T, [left_margin(Kolom), tab_width(0), right_margin(100),
                   write_options([quoted(true), numbervars(true),
                                  portray(false), spacing(next_argument)])]).

hasil_kontrak(bukti(_, _, _)).
hasil_kontrak([gagal(_, _) | _]).

%% jawaban toplevel tidak dipotong jadi ...
:- set_prolog_flag(answer_write_options,
                   [quoted(true), portray(true), max_depth(0), spacing(next_argument)]).