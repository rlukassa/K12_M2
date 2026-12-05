:- multifile triple/3.
:- dynamic triple/3.


%% CQ1: kuning bergerak 2 petak ke petak booing milik Gina

triple(kuning_cq1, rdf_type, racing_camel).
triple(kuning_cq1, racing_on, s4).
triple(biru_cq1, rdf_type, racing_camel).
triple(biru_cq1, racing_on, s5).
triple(gina, rdf_type, player).
triple(tile_gina, rdf_type, tile_booing).
triple(tile_gina, owned_by, gina).
triple(s4, rdf_type, space).
triple(s4, next_space, s5).
triple(s5, rdf_type, space).
triple(s5, next_space, s6).
triple(s6, rdf_type, space).
triple(s6, has_tile, tile_gina).

% tambahan Part 2
triple(kuning_cq1, has_color, kuning).
triple(die_cq1, rdf_type, racing_die).
triple(die_cq1, for_color, kuning).
triple(die_cq1, die_value, 2).


%% CQ2: putih membawa merah dan kuning, grey die hitam 3

triple(putih_cq2, rdf_type, crazy_camel).
triple(hitam_cq2, rdf_type, crazy_camel).
triple(merah_cq2, rdf_type, racing_camel).
triple(merah_cq2, directly_on, putih_cq2).
triple(kuning_cq2, rdf_type, racing_camel).
triple(kuning_cq2, racing_directly_on, merah_cq2).

% tambahan Part 2
triple(putih_cq2, has_color, putih).
triple(hitam_cq2, has_color, hitam).
triple(die_cq2, rdf_type, grey_die).
triple(die_cq2, for_color, hitam).
triple(die_cq2, die_value, 3).


%% CQ3: hitam tepat di atas putih, grey die putih 1

triple(hitam_cq3, rdf_type, crazy_camel).
triple(hitam_cq3, directly_on, putih_cq3).
triple(putih_cq3, rdf_type, crazy_camel).

% tambahan Part 2
triple(hitam_cq3, has_color, hitam).
triple(putih_cq3, has_color, putih).
triple(die_cq3, rdf_type, grey_die).
triple(die_cq3, for_color, putih).
triple(die_cq3, die_value, 1).


%% CQ4: hitam membawa hijau melewati finish

triple(hitam_cq4, rdf_type, crazy_camel).
triple(hitam_cq4, has_crossed_finish, true).
triple(hijau_cq4, rdf_type, racing_camel).
triple(hijau_cq4, directly_on, hitam_cq4).
triple(biru_cq4, rdf_type, racing_camel).
triple(kuning_cq4, rdf_type, racing_camel).
triple(merah_cq4, rdf_type, racing_camel).
triple(ungu_cq4, rdf_type, racing_camel).
triple(game_cq4, rdf_type, game).


%% CQ5: Ade dengan 2 tiket untuk unta peringkat 4

triple(ade, rdf_type, player).
triple(ade, holds_ticket, tiket_b1).
triple(ade, holds_ticket, tiket_b2).
triple(ade, money, 1).
triple(unta_cq5, rdf_type, racing_camel).
triple(unta_cq5, leg_rank, 4).
triple(tiket_b1, rdf_type, betting_ticket).
triple(tiket_b1, for_camel, unta_cq5).
triple(tiket_b2, rdf_type, betting_ticket).
triple(tiket_b2, for_camel, unta_cq5).


%% CQ6: Dina, unit 3 unta berhenti di petak tile miliknya

triple(dina, rdf_type, player).
triple(tile_dina, rdf_type, tile_cheering).
triple(tile_dina, owned_by, dina).
triple(unit_cq6, rdf_type, camel_unit).
triple(unit_cq6, has_member, merah_cq6).
triple(unit_cq6, has_member, kuning_cq6).
triple(unit_cq6, has_member, hijau_cq6).
triple(unit_cq6, located_on, s_cq6).
triple(merah_cq6, rdf_type, racing_camel).
triple(kuning_cq6, rdf_type, racing_camel).
triple(hijau_cq6, rdf_type, racing_camel).
triple(s_cq6, rdf_type, space).
triple(s_cq6, has_tile, tile_dina).

% tambahan Part 2
triple(unit_cq6, landed_on, s_cq6).


%% CQ7: Eko, 2 tiket hijau peringkat 1

triple(eko, rdf_type, player).
triple(eko, holds_ticket, tiket_h5).
triple(eko, holds_ticket, tiket_h3).
triple(hijau_cq7, rdf_type, racing_camel).
triple(hijau_cq7, leg_rank, 1).
triple(tiket_h5, rdf_type, betting_ticket).
triple(tiket_h5, for_camel, hijau_cq7).
triple(tiket_h5, ticket_value, 5).
triple(tiket_h3, rdf_type, betting_ticket).
triple(tiket_h3, for_camel, hijau_cq7).
triple(tiket_h3, ticket_value, 3).


%% CQ8: Fira sudah menaruh 1 finish card di leg ini

triple(fira, rdf_type, player).
triple(fira, placed_card, kartu_f1).
triple(kartu_f1, rdf_type, finish_card).
triple(kartu_f1, placed_on, slot_winner).
triple(kartu_f1, placed_in_leg, leg_sekarang).
triple(slot_winner, rdf_type, overall_winner_space).
triple(leg_sekarang, rdf_type, leg).


%% CQ9: uang Ani, Budi, Cici

triple(ani, rdf_type, player).
triple(ani, money, 18).
triple(budi, rdf_type, player).
triple(budi, money, 18).
triple(cici, rdf_type, player).
triple(cici, money, 15).


%% CQ10: taruhan overall winner
%% ani, budi, cici sudah player di CQ9

triple(dodi, rdf_type, player).
triple(ani, placed_card, kartu_ani).
triple(budi, placed_card, kartu_budi).
triple(cici, placed_card, kartu_cici).
triple(dodi, placed_card, kartu_dodi).
triple(kartu_ani, rdf_type, finish_card).
triple(kartu_ani, placed_on, slot_w).
triple(kartu_ani, guesses, hijau_cq10).
triple(kartu_ani, placement_order, 1).
triple(kartu_budi, rdf_type, finish_card).
triple(kartu_budi, placed_on, slot_w).
triple(kartu_budi, guesses, biru_cq10).
triple(kartu_budi, placement_order, 2).
triple(kartu_cici, rdf_type, finish_card).
triple(kartu_cici, placed_on, slot_w).
triple(kartu_cici, guesses, hijau_cq10).
triple(kartu_cici, placement_order, 3).
triple(kartu_dodi, rdf_type, finish_card).
triple(kartu_dodi, placed_on, slot_w).
triple(kartu_dodi, guesses, hijau_cq10).
triple(kartu_dodi, placement_order, 4).
triple(slot_w, rdf_type, overall_winner_space).
triple(hijau_cq10, rdf_type, racing_camel).
triple(biru_cq10, rdf_type, racing_camel).
triple(game_cq10, rdf_type, game).
triple(game_cq10, has_winner, hijau_cq10).


%% CQ11: merah berhenti di petak cheering milik Dina
%% dina sudah player di CQ6

triple(merah_cq11, rdf_type, racing_camel).
triple(merah_cq11, racing_on, s7_cq11).
triple(biru_cq11, rdf_type, racing_camel).
triple(biru_cq11, racing_on, s8_cq11).
triple(tile_cq11, rdf_type, tile_cheering).
triple(tile_cq11, owned_by, dina).
triple(s7_cq11, rdf_type, space).
triple(s7_cq11, next_space, s8_cq11).
triple(s7_cq11, has_tile, tile_cq11).
triple(s8_cq11, rdf_type, space).

triple(merah_cq11, landed_on, s7_cq11).