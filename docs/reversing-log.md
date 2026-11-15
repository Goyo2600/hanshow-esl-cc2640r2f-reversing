0xC22C | sub_C22C -> gfx_buffer_write_clamped | confianza media | usa get_validated_buffer_capacity(id,offset,src,len) + copy_bytes_A_to_B; 30 callers; nombre "gfx" heredado de anclas existentes, dominio real incierto0x1F0CC | sub_1F0CC -> hal_gpio_set_output_level | confianza alta | bitband 0x42441a00=GPIO+0xD0 DOE31_0; 0x400220C0-48=DOUTSET, -32=DOUTCLR; 18 callers
0xD750 | sub_D750 -> util_bswap32 | confianza alta | reimplementacion de REV; 10 callers
0xCE5C | sub_CE5C -> app_led_set_three_on_maybe | confianza baja | ids 1,14,0 con valor 1; semantica de led0_switch no verificada
0xC50C | sub_C50C -> sys_bit_refcount_acquire_maybe | confianza baja | tipo de estructura global desconocido; posible constraint/wake-lock de power
0xC78C | sub_C78C -> app_map_id_to_state_maybe | confianza baja | switch con 3 casos; globales en 0x20002a78/0x20002a82 sin identificar
0xC50C | sys_bit_refcount_acquire_maybe -> power_set_constraint_maybe | confianza media | pareja de 0xC128 (release); patron Power_set/releaseConstraint del SDK, no verificado contra fuente
0xC128 | sub_C128 -> power_release_constraint_maybe | confianza media | pareja de 0xC50C; global en 0x20003DA8
0xBC4C | sub_BC4C -> app_cfg_save_with_crc_maybe | confianza media | usa crc16_ccitt y copy_mem_and_checkcrc; que config es, sin identificar
0xD5DC | sub_D5DC -> pkt_crc16_with_trailer_maybe | confianza baja | semilla/constante en off_D5F4 sin analizar
0xDA90 | sub_DA90 -> app_flag_set_bit_maybe | confianza baja | global en off_DAA0+4 sin identificar
0x1F140 | sub_1F140 -> hal_ioc_set_input_pull_maybe | confianza media | 7 callers; llamado junto a hal_gpio_set_output_level; base 0x60081008 rara (posible alias), verificar
0xDB88 | sub_DB88 -> hal_ioc_port_configure_set | confianza media | base 0x40081000 = IOC; 7 callers
0xDB48 | sub_DB48 -> hal_gpio_set_dio4_high | confianza alta | 0x400220A0-16=0x40022090; 7 callers; uso de DIO4 (LED/enable?) sin identificar
0xDCF0 | sub_DCF0 -> app_state_byte_get_maybe | confianza baja | indirecto por puntero doble; estructura desconocida
0xDAA4 | sub_DAA4 -> app_flag2_set_bit_maybe | confianza baja | hermana de app_flag_set_bit_maybe (0xDA90)
0xD194 | sub_D194 -> app_clock_restart_with_timeout_maybe | confianza media | Clock_stop+Clock_setTimeout y salto a 0xD1AA (probable Clock_start); decompilador lo marca noreturn por JUMPOUT, 7 callers
0xCAFC | sub_CAFC -> app_cfg_load_with_crc_retry_maybe | confianza baja | Carga 18 bytes de config desde flash con copy_mem_and_checkcrc, hasta 3 reintentos
0x8BFC | sub_8BFC -> app_params_sanitize_maybe | confianza baja | Copia parametros de dos fuentes y fuerza campos a no-cero; acumula en global
0xDEAC | sub_DEAC -> util_struct_set_field_0x10 | confianza alta | Setter obj->+0x10 = val
0xDDAE | sub_DDAE -> util_struct_clear_field_0x8 | confianza alta | obj->+0x8 = 0
0xDCE4 | sub_DCE4 -> app_global_u32_get_maybe | confianza baja | Devuelve un u32 global (off_DCEC)
0xDAB8 | sub_DAB8 -> app_time_get64_maybe | confianza baja | Llamada indirecta por tabla (+0x30) devolviendo u64; probable lectura de tiempo/RTC
0xDA82 | sub_DA82 -> app_global_prev_word_set_maybe | confianza baja | Escribe val en word anterior a off_DA8C; pareja de 0xDA7C
0xDA7C | sub_DA7C -> app_global_word_set_maybe | confianza baja | Escribe val en global off_DA8C
0xDA04 | sub_DA04 -> app_default_cfg_copy_maybe | confianza media | Copia 28 bytes (7 words) de una constante en flash a dst
0xD354 | sub_D354 -> app_cfg_crc_valid_maybe | confianza baja | check_crcs(a1,26,global&0xFF00FFFF)==1
0xC894 | sub_C894 -> hal_chip_id_class_get_maybe | confianza baja | Lee registro global; si campo [15:0 desplazado]==0xB99A devuelve 3 si top nibble==0xB, si no 0; -1 si no coincide
0xA480 | sub_A480 -> util_for_each_4k_chunk | confianza media | Parte (addr,off,len) en trozos que no cruzan limite de 4096 y llama cb por cada uno
0x9C2C | sub_9C2C -> app_reg_to_level_lookup_maybe | confianza baja | Convierte campo de un registro (mV aprox) a nivel 0-7 por tabla de 7 bytes y lo guarda en global
0x1F2F4 | sub_1F2F4 -> hal_rx_fifo_read_blocking_maybe | confianza baja | Espera bit2 de base+12 y lee base+8; lectura bloqueante de periferico
0x1F230 | sub_1F230 -> hal_rx_fifo_try_read_maybe | confianza baja | Version no bloqueante de hal_rx_fifo_read_blocking_maybe: devuelve 1 si hay dato
0xC7BC | sub_C7BC -> app_sched_lock_clear_hooks_maybe | confianza baja | Swi_disable+Task_disable+setThreadType(3); si cfg[+0x10]!=0 escribe nullsub_22 en dos globales (0x200044C8/CC); 40 callers desde ROM (llamada ROM->flash), proposito real incierto
0x95E8 | sub_95E8 -> util_bitstream_read_bits_maybe | confianza media | Lector de bits LSB-first: (src,base,state{pos,curbyte,bitoff},nbits)->valor; lee bytes via gfx_buffer_write_byte_maybe (nombre previo dudoso, parece lectura de 1 byte); 19 callers (p.ej. sub_22A4 decodificador)
0x9D58 | sub_9D58 -> nv_file_write_maybe | confianza baja | (handle,off,src,len): valida capacidad, actualiza tamano de entrada si off+len lo excede, escribe en trozos de 4K via util_for_each_4k_chunk y marca dirty (|=1). Parece almacenamiento NV/flash, NO graficos: los nombres gfx_* previos (get_graphics_buffer, gfx_buffer_write_*) son sospechosos y conviene revisarlos
0xA79C | sub_A79C -> app_clock_set_mode_timeout_maybe | confianza media | (mode,n): Hwi_disable, Clock_stop, si mode==1 periodo=0, si mode==2 periodo=100000/[global]; setTimeout(5000*n) y salto a 0xA7D8 (Clock_start); hermana de app_clock_restart_with_timeout_maybe (0xD194); noreturn por JUMPOUT
0x3B1C | sub_3B1C -> power_rcosc_calibrate_state_machine_maybe | confianza baja | Maquina de estados (var en struct+0xE4, estados 1..12) que habilita clock AUX (AUXWUCClockEnable), usa DDI16BitfieldRead/Write y rearma Clock_start; estado 12 libera Power dependency 14 y constraint 2. Parece calibracion RCOSC/XOSC de PowerCC26XX, no confirmado; 6 callers
0xCF4C | sub_CF4C -> app_cfg_set_params_and_load_maybe | confianza baja | Guarda 5 parametros (3 bytes, 2 halfwords) en un struct global y llama a app_cfg_load_with_crc_retry_maybe; 5 callers
0xCB54 | sub_CB54 -> app_clock_restart_scaled_period_maybe | confianza media | (clk,n): Clock_stop, period=k*n (set field 0x10), setTimeout(k*n) y salto a 0xCB72 (Clock_start); parecida a 0xD194/0xA79C; noreturn por JUMPOUT; 5 callers
0xABD4 | sub_ABD4 -> app_led_apply_mask_maybe | confianza media | (mask): si flag global==1 llama app_led_set_three_on_maybe; si no, bit0->led0_switch(0), bit1->led0_switch(1), y si hay bits>=3, mask==0 o bit2 -> led0_switch(0xE); 5 callers (sub_ABD0 wrapper, sub_7E4C, sub_9508)
0xA8A4 | sub_A8A4 -> util_huffman_decode_symbol_maybe | confianza media | (src,base,tree,bitstate): recorre arbol Huffman (nodo = 2 hijos de 16 bit; bit0->low, bit1->high) leyendo bits LSB-first del stream hasta nodo hoja (bit31); el estado {pos,curbyte,bitoff} es el mismo de util_bitstream_read_bits_maybe. Usado por sub_22A4 (probable inflate/descompresor) y sub_8384
0x6260 | sub_6260 -> util_huffman_build_tree_maybe | confianza media | (lens,n,tree): construye arbol Huffman canonico desde longitudes de codigo (cuenta por longitud, 16 niveles, next_code); hojas marcadas con bit31=simbolo. Companero de util_huffman_decode_symbol_maybe; llamado 4 veces desde sub_22A4
0x6688 | sub_6688 -> nv_flash_fill_range_rmw_maybe | confianza baja | (addr,len): rellena rango de flash con valor constante (relleno via __memfill_) preservando bytes vecinos con lectura-modificacion-escritura por sectores de 4K (copy_bytes_A_to_B + callback cb); parece borrado parcial. Valor de relleno dudoso (decompilador muestra &loc_FE, probable 0xFF); buffer 4K en pila
0xDBB8 | sub_DBB8 -> util_struct_init_cursor_maybe | confianza baja | (p): p[0]=0,p[1]=0,p[3]=0,p[2]=-1; inicializa struct de 4 words (posible cursor/estado con indice -1); 3 callers desde sub_3584/sub_3E3C
0xDA40 | sub_DA40 -> app_state_reset_unless_11_maybe | confianza baja | Si byte de estado global != 11 llama app_state_reset_maybe (tail); 3 callers en sub_1330 (maquina de estados?)
0xD630 | sub_D630 -> app_mailbox_drain_maybe | confianza media | Llama 20 veces Mailbox_pend(mbox global, buf local, timeout 0) para vaciar mensajes pendientes sin bloquear; args a3/a4 solo se guardan en pila; 3 callers en sub_1330
0xD170 | sub_D170 -> app_cfg_block21_load_with_crc_retry_maybe | confianza baja | copy_mem_and_checkcrc(flash+0x1CEA0+88*4, 1024, dst, 21) hasta 3 reintentos hasta resultado==1; hermana de app_cfg_load_with_crc_retry_maybe (0xCAFC, 18 bytes); 3 callers
0xAC74 | sub_AC74 -> app_cfg_crc16_compute_maybe | confianza baja | memcpy 34B + crc16_ccitt sobre 35 bytes y llama sub_ACA6; 4 callers
0xCCA4 | sub_CCA4 -> hal_reg_wait_read_maybe | confianza baja | Espera bit2 base+4 (o flag global==1) y lee word; 3 callers
0xC1C4 | sub_C1C4 -> app_list_copy_current_and_advance_maybe | confianza baja | Copia len bytes a pila y llama app_list_advance_clear_flag_maybe; 3 callers
0x1F1D4 | sub_1F1D4 -> hal_vims_mode_enable_if_maybe | confianza media | if(a1) VIMSModeSet(base,1) via tabla ROM
0x1EEEC | sub_1EEEC -> hal_vims_disable_wait_save_mode_maybe | confianza media | Guarda modo VIMS, lo pone a 0 y espera; devuelve modo previo. Pareja de 0x1F1D4
0xDE0C | sub_DE0C -> util_u8_set | confianza alta | *p = val
0xDCD8 | sub_DCD8 -> util_out_u32_set_checked | confianza alta | NULL->2, si no *p=val ret 0
0xDC90 | sub_DC90 -> app_semaphore_construct_binary_global | confianza media | osal_semaphore_construct_binary(struct global,1)
0xDC64 | sub_DC64 -> util_is_mode_0_or_3_maybe | confianza media | a1==0||a1==3
0xDC18 | sub_DC18 -> app_clock_stop_global | confianza media | Clock_stop de handle global
0xDC08 | sub_DC08 -> app_global_u8_times_200_maybe | confianza baja | 200*byte global
0xDB98 | sub_DB98 -> app_global_16b_copy_set_maybe | confianza baja | memcpy 16B a buffer global
0xDAE8 | sub_DAE8 -> hal_rx_fifo_try_read_dup_maybe | confianza baja | Igual que 0x1F230 pero con base como argumento
0xD7B4 | sub_D7B4 -> hal_field_16_3b_get_or_neg1_maybe | confianza baja | bits[18:16] de registro, >=6 -> -1
0xD79C | sub_D79C -> hal_temperature_offset_get_maybe | confianza media | byte con signo de Temperature_Offsets, alto/bajo segun a1
0xAD14 | sub_AD14 -> hal_ssi1_xfer_byte_drain_rx_maybe | confianza baja | SSI1: envia byte, drena FIFO RX y espera/lee resultado; si flag global==1 salta a fragmento AD52. 12 callers
0xDE3C | sub_DE3C -> util_thunk_struct_set_fields_maybe | confianza media | thunk a sub_DDD8: p[2]=a2; p[1]=a3
0xAD52 | sub_AD52 -> util_pop_fragment_AD52_maybe | confianza baja | Fragmento POP{R1-R4,R7,PC} mal delimitado (epilogo compartido, literal pool de AD14); no es funcion real
0x1F30C | sub_1F30C -> hal_ssi_wait_tnf_put_data_maybe | confianza media | Espera bit1 de reg+0xC (TNF de SSI SR) y escribe a2 en reg+8 (DR)
0x1E8F2 | sub_1E8F2 -> hal_trap_infinite_loop_a | confianza media | while(1); handler por defecto/trap
0xDE80 | sub_DE80 -> osal_queue_get_slot_init_thunk_maybe | confianza baja | thunk a sub_C3CC: con BASEPRI elevado fija a1[6]=1<<n, a1[5]=n y a1[10]=Queue_get; n==-1 -> 5
0xDD38 | sub_DD38 -> app_rf_close_global | confianza alta | RF_close(handle RF global)
0xDA68 | sub_DA68 -> app_rf_set_freq_channel_maybe | confianza baja | wrapper de sub_5A18(byte global,2401,0): postea comando RF (2401 = frecuencia MHz?) y busca en tabla de 37 entradas
0xD76A | sub_D76A -> hal_trap_infinite_loop_b | confianza media | while(1); handler por defecto/trap
0xCB36 | sub_CB36 -> app_cfg_block19_load_with_crc_retry_maybe | confianza baja | copy_mem_and_checkcrc(flash+0x1CEA0+352,1536,dst,19) con reintentos hasta resultado==1; hermana de 0xD170/0xCAFC; fragmento (contador r4 no inicializado)
0xC918 | sub_C918 -> app_slot_mask_set_if_match_maybe | confianza baja | (val,idx): si idx<count y tabla[idx]==val escribe 1<<idx en reg global y ret 0, si no ret 2
0xC6BC | sub_C6BC -> app_copy_entries_until_25_maybe | confianza baja | Bucle de copy_bytes_A_to_B de 68 bytes hasta que un byte==25 o (n+1)/2 iteraciones
0xC53C | sub_C53C -> rf_run_schedule_cmd_set_params_maybe | confianza media | Rellena campos (+0x10 half,+0x18,+0x1C) de un RF_Op global y llama RF_runScheduleCmd
0xC4DC | sub_C4DC -> hal_ssi1_write_buf_maybe | confianza media | (buf,n): si flag global==1 ret 255; si no envia n bytes por SSI1 con hal_ssi1_tx_byte_wait + hal_reg_wait_read; ret 0
0xC190 | sub_C190 -> app_err_code_select_maybe | confianza baja | Si campo de estado global tiene nibbles ==1, escribe 152 (a1 2/4) o 151 en global
0x1F0F4 | sub_1F0F4 -> hal_ssi0_write_buf_drain_rx_maybe | confianza media | SSI0 TX buf; 7 callers; a3/a4 sin uso real
0xCFC0 | sub_CFC0 -> hal_ssi1_cmd_nibble_read_byte_maybe | confianza media | Transaccion SPI estilo lectura de registro; 4 callers
0xD49A | sub_D49A -> hal_ssi1_cmd80_write_buf_maybe | confianza media | Escritura de buffer/FIFO tras comando 0x80; 2 callers
0xCFE4 | sub_CFE4 -> hal_ssi1_cmd_write_reg_maybe | confianza media | Escritura de registro SPI; 2 callers
0xC0C0 | sub_C0C0 -> hal_pin_setiocfg_checked_maybe | confianza baja | 2 callers; semantica de expect incierta
0xBF74 | sub_BF74 -> app_leds_off_by_mask_maybe | confianza baja | Hermana de led0_switch; 2 callers
0xBC88 | sub_BC88 -> app_clock_stop_by_state_maybe | confianza baja | 2 callers; mapeo estado->clock sin confirmar
0xB778 | sub_B778 -> app_bitmap_clear_bit_checked_maybe | confianza media | Bitmap de ids/handles asignados; 2 callers
0xB054 | sub_B054 -> app_gfx_write_entry_if_changed_maybe | confianza baja | 2 callers; gfx_buffer_write_clamped es ancla; semantica incierta
0xAFC4 | sub_AFC4 -> app_params_defaults_init_maybe | confianza baja | 2 callers; probablemente parametros de conexion/adv por defecto
0xAC24 | sub_AC24 -> app_params_update_post_sem_maybe | confianza baja | 2 callers; truncado en la lectura
0xA9A0 | sub_A9A0 -> app_state_tables_reset_maybe | confianza baja | 2 callers
0x9738 | sub_9738 -> hal_hf_osc_rtc_calibrate_maybe | confianza baja | OSCClockSourceGet/DDI16BitfieldRead/AONRTC; 2 callers; lectura truncada
0x9060 | sub_9060 -> crypto_session_alloc_slot_maybe | confianza media | Semaphore pend/post + Configure_CRYPTO; 2 callers (0x8c7c,0x8cfa)
0x8DF4 | sub_8DF4 -> rf_cmd_setup_and_post_maybe | confianza baja | 2 callers; truncado
0x7BEC | sub_7BEC -> drv_pin_open_maybe | confianza media | Parece TI Driver PIN_open(state,pinCfg); tabla de handles por pin en global+37*4; 5 callers; devuelve NULL si pin ocupado
0x1EFC4 | sub_1EFC4 -> epd_spi_send_const_byte6_maybe | confianza baja | Envia 1 byte constante 0x06 por SSI0 con pin EPD toggled (probable CS); ret 0/-3; 2 callers (0x1e8a2,0x1eacc); args no usados
0xCC54 | sub_CC54 -> app_radio_tx_load_start_wait_maybe | confianza baja | cmd80 write buf + reg4=0x55 + poll ctx[6] / reg7&8 -> err 11; 2 callers (0x1a22,0x1b44); chip SPI externo no identificado
0xB09C | sub_B09C -> osal_timer_set_next_tick_maybe | confianza baja | Clamp tick>=now+6 y escribe en global (compare); usa AONRTCCurrentCompareValueGet via puntero; callers 0xc4ce y ROM 0x10019f86 (sysbios)
0x8384 | sub_8384 -> inflate_read_code_lengths | confianza alta | Patron deflate 16/17/18 inequivoco; callees ya llamados util_huffman_decode_symbol_maybe/util_bitstream_read_bits_maybe; 2 callers (0x2488,0x24be)
0x6BF8 | sub_6BF8 -> app_rf_send_pkt_repeat_maybe | confianza baja | Paquete 26B con cabecera 0x85/0x86 segun global+16, entrada de 16B de tabla, CRC16; bucle a2 envios; 2 callers (0x721e,0xa766)
0x7524 | sub_7524 -> rf_dispatch_cmd_to_doorbell | confianza media | Equivalente a RF_dispatchCmd del RF driver; usa RFC_DBELL_CMDR/RFACKIFG; 2 callers (0x5700,0x79e0)
0x3784 | sub_3784 -> util_udiv64_shift_subtract_maybe | confianza media | Division u64 por shift/sub desenrollado (shifts 16/8/4...); 498 bytes; 2 callers (0xc874,0xd230); resultado exacto (cociente/resto) sin verificar
0xB4F4 | sub_B4F4 -> hal_ssi_config_set_exp_clk_tail_maybe | confianza baja | Cola de SSIConfigSetExpClk (CPSR/SCR); inicio de funcion real probablemente antes de 0xB4F2; caller 0x12e raro (vector?)
0x1F2CE | sub_1F2CE -> util_call_obj_fn_slot1 | confianza media | Thunk: (*(a1+4))(); 1 caller (0x1e438)
0x1F2A4 | sub_1F2A4 -> hal_ssi_data_put_nonblocking | confianza alta | Patron SSIDataPutNonBlocking (SR=+0xC bit1 TNF, DR=+8); 1 caller (0x1ef32)
0x1EF5C | sub_1EF5C -> hal_read_dio2_temp_iocfg_maybe | confianza media | Salva/restaura IOC_IOCFG2 y lee GPIO_DIN31_0&4; 1 caller (0x1e3aa); candidato: lectura de pin MISO/BUSY de EPD. Nota: 0x1F1F0 no es hoja (llama sub_1F294, tail call no detectado por mi filtro)
0x1EE28 | sub_1EE28 -> SSIConfigSetExpClk | confianza alta | Idéntico a driverlib (CPSR/SCR loop); 1 caller (0x1e4bc); sin firma FLIRT por inlining de division. 0xB4F4 es una variante hermana/fragmento
0x1ED50 | sub_1ED50 -> ti_auto_init_process_tables | confianza alta | Patron cinit/copy table de TI (entradas 12B: src,dst,size; size==0 -> handler descompresion); 1 caller (0x1e972) probable _c_int00/boot
0x1EBBC | sub_1EBBC -> hal_prcm_periph_run_disable_power_off_maybe | confianza baja | Llamadas via ROM table PRCM (indices 8=PRCMPeripheralRunDisable,6=PowerDomainOff,13=PowerDomainStatus); 1 caller (0x1f01c); sin determinar que dominio/periferico exacto
0x1EF24 | sub_1EF24 -> hal_ssi0_read_buf_maybe | confianza media | Lee a2 bytes por SSI0 enviando 0 (dummy) y volcando RX a a1; ret 0 ok/-1 si TX FIFO llena; 3 callers (0x1eca2,0x1ecd2,0x1ed2a)
0x1F242 | sub_1F242 -> hal_ssi0_rx_fifo_drain | confianza alta | Vacia la RX FIFO de SSI0 (0x40000000) leyendo hasta que no haya datos; 1 caller (0x1ed12)
0x1F208 | sub_1F208 -> sys_halt_irq_disabled_maybe | confianza media | noreturn: desactiva IRQs, escribe 1 en global y bucle infinito (assert/fatal); 1 caller (0x1e40e)
0x1F1B8 | sub_1F1B8 -> hal_gpio_pin_cfg_and_set_high_maybe | confianza baja | set_IOCFG_index(pin,0,0x6000) y escribe 1 en alias GPIO DOUT por pin (0x42441a00 | 4*idx); 1 caller (0x1eb14)
0x1F19C | sub_1F19C -> flash_sector_erase_rom_wrapper_maybe | confianza media | Llama a entrada +0x14 de tabla ROM FLASH (0x100001a8) con 1 arg (direccion de sector) y luego limpia un bit-band; 1 caller (0x1ee8a)
0x1F180 | sub_1F180 -> flash_program_rom_wrapper_maybe | confianza media | Llama a entrada +0x18 de tabla ROM FLASH con (buf,addr,len) y luego limpia un bit-band; 1 caller (0x1f0b8)
0x1F160 | sub_1F160 -> app_flash_marker_byte_is_0x40_maybe | confianza baja | Copia 1 byte desde 0x1da40 (flash) y devuelve ==0x40; 1 caller (0x1e392)
0x1E968 | sub_1E968 -> ti_cinit_pinit_run | confianza media | Corre ti_auto_init_process_tables, tabla de init (indice->handler) y lista de constructores pinit; patron boot TI _c_int00 tail; 1 caller (0x1eece)
0x1F07C | sub_1F07C -> app_flash_signature_check_maybe | confianza baja | Copia 19 bytes desde flash (dword_1D544+47) y compara dword con constante; 1 caller (0x1e3d4)
0x1EB64 | sub_1EB64 -> hal_vims_prcm_power_down_seq_maybe | confianza baja | Secuencia via tablas ROM PRCM (+0x18 arg 0x20, +0x38) y VIMS (+4, modo 3); 1 caller (0x1f29e)
0x1EA40 | sub_1EA40 -> app_select_ops_by_flag_and_call_maybe | confianza baja | Extrae bit24 de un campo de 4 bytes, elige tabla de ops y llama (*v9)[5]; ret 0/1; 1 caller (0x1e3dc)
0x1E8F4 | sub_1E8F4 -> app_image_crc16_calc_maybe | confianza media | Lee en bloques de 4096 via callback de tabla de ops y acumula crc16_ccitt; devuelve CRC final; 1 caller (0x1e5b6)
0x1E778 | sub_1E778 -> sys_trim_setup_rom_sequence_maybe | confianza media | Secuencia SETUP_ROM (TrimDevice-like: 3 llamadas a SETUP_ROMTable) + AUX_WUC; recibe a1; 1 caller (0x1e534) probable SetupTrimDevice/boot
0x1E6E4 | sub_1E6E4 -> hal_ssi_pins_cfg_maybe | confianza alta | Asigna pines a IOC (SSI0: idx 9..12; SSI1: 33..36) segun base a1 (0x40000000=SSI0); -1 = no usar. Orden a2..a5 = CLK/FSS/RX/TX probable; 1 caller (0x1e4ce)
0xDEB0 | sub_DEB0 -> util_get_field_0x10_maybe | confianza baja | Getter trivial: devuelve *(a1+16); 1 caller (0xba84); hermana 0xDEA8 devuelve u16 en +20 (caller 0xdb3a): mismo struct desconocido
0x1EFF4 | sub_1EFF4 -> ext_flash_power_down_wait_maybe | confianza media | Envia 0xB9 (deep power-down) por SSI0 con CS toggled y espera hasta 10 sondeos de ID validos
0xDB38 | sub_DB38 -> util_u16_field_0x14_nonzero_maybe | confianza baja | Devuelve si el u16 en +0x14 del struct (via getter) es distinto de 0
0x1EC14 | sub_1EC14 -> sys_halt_loop_maybe | confianza media | noreturn: llama nop stub y bucle infinito (fatal)
0xDD90 | sub_DD90 -> util_set_u32_minus1 | confianza media | Escribe -1 en *p y lo devuelve
0xDD7E | sub_DD7E -> util_call_obj_vfn_slot5 | confianza media | Thunk: (*(*a1+20))(a1) llamada a vtable slot 5
0xDD74 | sub_DD74 -> util_call_obj_vfn_slot0 | confianza media | Thunk: (**a1)(a1) llamada a vtable slot 0
0xDD50 | sub_DD50 -> app_clock_stop_global | confianza media | Llama ti_sysbios_knl_Clock_stop con el handle global
0xDD08 | sub_DD08 -> util_call_obj_vfn_slot6_arg2 | confianza media | Thunk: (*(*a1+24))(a2) vtable slot 6 con a2
0xDCCC | sub_DCCC -> util_fixed_point_sq_sub_maybe | confianza baja | ((a*a>>16)>>6)-a como s16; aritmetica de punto fijo
0xDCA8 | sub_DCA8 -> util_is_zero_u32_ptr | confianza alta | Devuelve *a1==0
0xDC80 | sub_DC80 -> app_time_get64_shr16_maybe | confianza media | app_time_get64_maybe()>>16 (32 bits altos de tiempo)
0xDC56 | sub_DC56 -> hal_assert_chip_class_3_maybe | confianza media | Cuelga en bucle infinito si hal_chip_id_class_get_maybe()!=3
0xDC48 | sub_DC48 -> util_set_field_8_if_flag2_maybe | confianza baja | Si (a1[3]&2) guarda a2 en a1[2] y devuelve 1, si no 0
0xDD5C | sub_DD5C -> util_load_literal_off8_maybe | confianza baja | Devuelve una palabra cargada desde direccion literal+8
0x64 | sub_64 -> sys_thunk_to_off_6C_maybe | confianza baja | Thunk: llama a la funcion en off_6C; caller 0x74 y refs RAM (vector/stub)
0xB398 | sub_B398 -> app_event_listener_dispatch_maybe | confianza media | Lista via off_B3D8; entry+8 mask, +12 cb, +16 arg; 7 callers (0x3168,0x318c,0x32e2,0x3308,0x8a1a,0x8a5a,0xb9c8)
0x770C | sub_770C -> app_busy_flags_clear_and_notify_maybe | confianza baja | Usa util_u16_field_0x14_nonzero_maybe sobre 2 objetos; 3 callers (0x1faa,0x4638,0x918c)
0xAEDC | sub_AEDC -> hal_rx_read_bytes_maybe | confianza baja | Usa util_set_field_8_if_flag2_maybe + hal_reg_wait_read_maybe; callers 0xc464,0xd490; periférico por identificar
0x22A4 | sub_22A4 -> gzip_decompress_to_gfx_buffer_maybe | confianza media | Magic 35615=0x8B1F; callees inflate_read_code_lengths/huffman/gfx_buffer_write; callers 0x2e0a,0x41a2; firma exacta sin confirmar
0xBC | sub_BC -> sys_call_off_C4_thunk_maybe | confianza baja | caller 0x28c; vector/stub
0xB4EC | sub_B4EC -> hal_ssi_config_set_exp_clk_thunk_maybe | confianza media | caller 0x6ea2; wrapper de SSIConfigSetExpClk-like
0xD72C | sub_D72C -> sys_swi_construct_wrapper | confianza alta | caller 0xba54
0xDBA8 | sub_DBA8 -> app_call_global_obj_vfn_slot0 | confianza media | caller 0x5e06
0xDBD8 | sub_DBD8 -> util_copy_3_dwords_from_global | confianza media | caller 0xb744
0xDB68 | sub_DB68 -> hal_reg_write_1_then_0_maybe | confianza baja | caller 0x6944; registro por identificar
0xDB78 | sub_DB78 -> hal_reg_wait_bit0_clear_read_next_maybe | confianza baja | caller 0x6960; polling
0xDA18 | sub_DA18 -> sys_halt_irq_disabled_b_maybe | confianza media | caller 0x499c
0xDA2C | sub_DA2C -> app_counter_wrap_above_150_maybe | confianza baja | caller 0x16a2; contador/índice acotado
0xD944 | sub_D944 -> sys_stack_canary_check_maybe | confianza baja | caller 0xdd6e; posible check de integridad/canary
0xD9DC | sub_D9DC -> hal_reg_get_bit_off40_maybe | confianza baja | caller 0x5e50; periférico por identificar
0xDACC | sub_DACC -> sys_clock_tick_log_and_dispatch_maybe | confianza baja | caller 0xd44e; probable ISR/handler de tick
0x9154 | sub_9154 -> rf_cmdq_idle_stop_timers_maybe | confianza media | Usa RF_releasePowerConstraint/Clock_stop/Hwi; 10 callers (0x5072,0x5ae4,0x688c,...); a1=RF handle
0xC43C | sub_C43C -> hal_ssi1_cmd_read_bytes_maybe | confianza media | 6 callers (0x1cbc,0x1cf4,0x2a56..); probable flash/SPI externa o display; args (cmd16,buf,len) orden r0,r2=buf,r1=len
0xBA20 | sub_BA20 -> sys_swi_construct_with_params_maybe | confianza media | Decompilacion marca noreturn por artefacto; callers 0x35f8,0x3630,0x3f7a
0x4558 | sub_4558 -> rf_cmd_done_dispatch_next_maybe | confianza media | Cadena de callbacks con id 0x803/0x804; callers 0x2138,0x549e; similar a RF_dispatchNextCmd del RF driver
0x1F1F0 | sub_1F1F0 -> crt_call_main_with_args_maybe | confianza baja | caller 0x1eed2 en boot; sub_1F294 sin resolver probable main
0x1EF5A | sub_1EF5A -> sys_hang_forever_maybe | confianza media | Se referencia a si misma; probable abort/default handler
0x1EC1C | sub_1EC1C -> crt_exit_run_handlers_maybe | confianza media | caller 0x1eed8 justo tras main-call; noreturn
0x1E0C8 | sub_1E0C8 -> oad_image_copy_verify_flash_maybe | confianza media | caller 0x1e602; probable bootloader/OAD; tabla de 20 bytes por entrada
0xDDFC | sub_DDFC -> sys_thunk_to_cbd8_maybe | confianza baja | caller 0xad78; sub_CBD8 sin resolver
0xDC28 | sub_DC28 -> hal_nvic_trigger_irq_maybe | confianza media | caller 0xde38
0xDB1E | sub_DB1E -> sys_startup_start_mods_maybe | confianza media | Referenciada desde ROM 0x1001c446 (hook)
0xDB0C | sub_DB0C -> util_set_byte_16_or_18_by_hdr_maybe | confianza baja | caller 0x14ba; significado de 16/18 por identificar
0xD9C8 | sub_D9C8 -> util_scale_q4_by_ratio_4095_maybe | confianza baja | caller 0xb5a0
0xD99E | sub_D99E -> sys_bios_exit_maybe | confianza media | Referenciada desde ROM 0x1001be86; noreturn
0xD95C | sub_D95C -> util_dlist_remove | confianza alta | caller 0xd322
0xD8BC | sub_D8BC -> crt_call_main_noreturn_alt_maybe | confianza baja | caller 0xb2a8; sub_C46E sin resolver; gemelo de crt_call_main_with_args_maybe
0xD6D8 | sub_D6D8 -> hal_pin_open_global_a_or_halt_maybe | confianza baja | caller 0xc474; gemelo de 0xD6A0; pines por identificar
0xD6A0 | sub_D6A0 -> hal_pin_open_global_b_or_halt_maybe | confianza baja | caller 0xbab2; gemelo de 0xD6D8
0xD684 | sub_D684 -> util_set_flag_copy_u16_ret3_maybe | confianza baja | caller 0x19da; semantica por identificar
0xBDEC | sub_BDEC -> rf_run_cmd_3803_sync_maybe | confianza media | 4 callers (0x3fc8,0x4404,0x69b8,0xa3c8); RF_Op global 0x20004394; significado de cmd 0x3803 por identificar
0xC0F4 | sub_C0F4 -> hal_pin_setiocfg_dup_arg_maybe | confianza baja | caller 0xbf04; cae en sub_C0F6 (sin callers directos)
0xD314 | sub_D314 -> util_dlist_remove_irq_safe | confianza alta | callers RF_close 0x50ac, sub_A7FC 0xa7fc
0x8D78 | sub_8D78 -> rf_queue_define_queue | confianza alta | caller 0xd104; coincide con RFQueue.c de ejemplos TI (status@+4, config@+5, length@+6)
0x8758 | sub_8758 -> app_trimmed_mean10_apply_offsets_maybe | confianza baja | caller 0x1330; posible medida RSSI/temperatura/bateria con calibracion; globales off_87D0/87D4/87D8/87DC por identificar
0x80A8 | sub_80A8 -> hal_ssi_pins_ioc_configure_maybe | confianza media | caller 0x6e2c; port ids coinciden con IOC_PORT_MCU_SSI*_{RX,TX,FSS,CLK}; orden rx/tx/fss/clk inferido
0x7E4C | sub_7E4C -> app_led_pattern_play_sem_pend_maybe | confianza media | caller 0xa074; usa app_led_apply_mask_maybe/app_led_set_three_on_maybe
0x813C | sub_813C -> app_gfx_buffer_exec_cmds_maybe | confianza baja | caller 0x8868; tabla off_81C0 de 17 handlers por identificar
0x8014 | sub_8014 -> hal_reg_write3_wait_ready_maybe | confianza baja | caller 0x68f4; periferico por identificar
0x84A0 | sub_84A0 -> SetupTrimDevice | confianza media | caller 0x73d0 (arranque); coincide con driverlib setup.c; no confirmado byte a byte
0x852C | sub_852C -> app_tasks_construct_maybe | confianza media | caller 0xc46e (sub_C46E, tambien candidato a main); nombres de tareas por identificar
0x88F0 | sub_88F0 -> app_cfg_load_verify_crc16_maybe | confianza media | caller 0x7d1c; origen del bloque dword_1D544+303 (flash/NV) por identificar
0x82F4 | sub_82F4 -> app_clock_restart_cfg_timeout_maybe | confianza baja | caller 0x1330; noreturn probable artefacto; estructura de config por identificar
0x8974 | sub_8974 -> app_pkt_validate_crc_restart_clock_maybe | confianza baja | caller 0x1330; protocolo propietario por identificar; usa funciones _maybe de nivel inferior
0x9244 | sub_9244 -> app_pkt_build_crc16_maybe | confianza media | caller 0x2980; contraparte de validacion app_pkt_validate_crc_restart_clock_maybe (posible); campos por identificar
0xCE84 | sub_CE84 -> hal_flash_erase_sector_led_indicated_maybe | confianza media | caller 0x5b90; Task_disable/enable alrededor; a1=direccion sector probable
0xCCCC | sub_CCCC -> util_dlist_enqueue_job_maybe | confianza baja | caller 0x3670; campos del nodo por identificar; callers 0x3670,0x63e8
0xD4B8 | sub_D4B8 -> hal_ssi1_send_ce_55_after_dio4_pulse_maybe | confianza baja | caller 0xb880; periferico externo por SPI por identificar; caller 0xb880
0xD47C | sub_D47C -> hal_ssi1_cmd_a0_read_bytes_maybe | confianza baja | caller 0xb122; caller 0xb122; pareja de hal_ssi1_send_ce_55_after_dio4_pulse_maybe; orden len/buf segun comentarios del desensamblado
0xD008 | sub_D008 -> hal_osc_switch_then_store_rtc_maybe | confianza baja | caller 0x9890; caller 0x9890; semantica de OSCTable[1] y RTC function por confirmar
0xCF24 | sub_CF24 -> app_clock_a_restart_timeout_ms_maybe | confianza baja | caller 0x970e; caller 0x970e; hermana de app_clock_b_restart_timeout_ms_maybe; Hex-Rays marca noreturn por artefacto
0xCEFC | sub_CEFC -> app_clock_b_restart_timeout_ms_maybe | confianza baja | caller 0x16c4; caller 0x16c4; hermana de app_clock_a_restart_timeout_ms_maybe
0xCE34 | sub_CE34 -> hal_pin_open_and_set_output_or_halt_maybe | confianza media | caller 0xcf88; caller 0xcf88; patron PIN_open + PIN_setOutputValue tipico TI
0xCD94 | sub_CD94 -> app_clock_create_oneshot_maybe | confianza baja | caller 0x4d38; caller 0x4d38; funcion callback/periodo del Clock por identificar
0xCD6C | sub_CD6C -> app_timeout_check_reset_state_maybe | confianza baja | caller 0x889a; caller 0x889a; struct de 6 bytes por identificar
0xCD44 | sub_CD44 -> app_state_init_from_default_copy_maybe | confianza baja | caller 0xde94; caller 0xde94; struct de 0x68 bytes por identificar
0xCD1C | sub_CD1C -> ti_sysbios_knl_Clock_scaleMsToTicks_maybe | confianza baja | caller 0x77e8; caller 0x77e8; firma/args exactos por confirmar; patron de Clock_tickPeriod en SYS/BIOS
0xCBD8 | sub_CBD8 -> ti_sysbios_knl_Clock_getTimeout__E | confianza media | caller 0xddfc; caller 0xddfc (sys_thunk_to_cbd8_maybe); coincide con Clock_getTimeout de SYS/BIOS; offsets +8 period/+12 curSet/+20 active
0xCBAC | sub_CBAC -> ti_sysbios_knl_Clock_getTicksUntilInterrupt__E | confianza media | caller 0x64fc; caller 0x64fc; patron Clock_getTicksUntilInterrupt SYS/BIOS
0xCC02 | sub_CC02 -> app_cmd_sleep_ms_ret30_maybe | confianza baja | caller 0x13fe; caller 0x13fe; probable parser de comando con retardo; sentido de 30 por identificar
0xD874 | sub_D874 -> hal_flash_erase_app_region_maybe | confianza media | callers 0x4a62,0x53a6,0x583e,0x7344,0x7846; probable borrado de region de imagen/OTA
0xB878 | sub_B878 -> hal_ssi1_ext_write_block_addr10_maybe | confianza baja | callers 0x9b90,0x9ba8,0x9bbe; chip externo SPI por identificar
0xB0E4 | sub_B0E4 -> hal_ssi1_ext_rx_poll_read_pkt_maybe | confianza baja | callers 0x1954,0x1aa6; ctx struct (+1 estado,+6 abort) por identificar
0x1E390 | sub_1E390 -> boot_oad_main_maybe | confianza baja | caller 0x1f29a; parece bootloader; nullsub_3 args (14/1,2/5/50,100) por identificar
0xCAD0 | sub_CAD0 -> app_copy_mem_checkcrc_retry3_maybe | confianza baja | caller 0xacb8; dst &dword_1CEA0[88]=0x1D000, tamano 2560; semantica retorno de copy_mem_and_checkcrc por confirmar (=1 ok?)
0xCA78 | sub_CA78 -> app_copy_mem_checkcrc_retry3_3072_maybe | confianza baja | caller 0x5db4; hermana de 0xCAD0 (2560)
0xC9F4 | sub_C9F4 -> app_clock_create_b_init_maybe | confianza baja | caller 0x4d30; hermana de 0xC9C8 (llamadas consecutivas 0x4d30/0x4d34); callback y periodo por identificar
0xC9C8 | sub_C9C8 -> app_clock_create_a_init_maybe | confianza baja | caller 0x4d34; hermana de 0xC9F4; callback y periodo por identificar
0xC970 | sub_C970 -> app_cfg_apply_state_params_maybe | confianza baja | caller 0x7f5a; struct global (off_C998) por identificar
0xC8C0 | sub_C8C0 -> app_tbl_fill_0xfe_load12_maybe | confianza baja | caller 0xa542; tabla/estructura global por identificar
0xC864 | sub_C864 -> app_time_floor_to_period_maybe | confianza baja | caller 0x1001bee6 (ROM, tipo Clock/timer de SYS/BIOS?); semantica exacta por confirmar
0xC68C | sub_C68C -> app_cfg_validate_crc_by_type_maybe | confianza baja | caller 0x156a; formato del bloque (tipo en bits altos del byte 0) por identificar
0xC5CC | sub_C5CC -> rf_ram_cfg_copy_init_maybe | confianza baja | caller 0xde90; contenido de la config RF por identificar
0xC4A8 | sub_C4A8 -> app_time_schedule_next_period_maybe | confianza baja | caller 0x1001bee6+0x20 (ROM 0x1001bf06); semantica del objeto (+40 periodo,+48 base,+56 proximo) por confirmar
0xC408 | sub_C408 -> app_state_reset_check_default_maybe | confianza baja | caller 0xde84 (arranque, junto a 0xde90/0xde94); maquina de estados por identificar
0x9B60 | sub_9B60 -> hal_ssi1_ext_write_paged_maybe | confianza media | callers 0x1c8c,0x1c96,0x5f9c,0xcc94; paginado 16B tipo EEPROM/flash SPI; chip por identificar
0x1F294 | sub_1F294 -> boot_main_oad_then_power_down_maybe | confianza media | callers 0x1f200; wrapper de arranque del bootloader
0xC7FC | sub_C7FC -> ti_sysbios_BIOS_startFunc__I | confianza alta | callers 0x1001beb6; secuencia identica a SYS/BIOS BIOS_startFunc
0xC3CC | sub_C3CC -> sysbios_sched_obj_init_prio_mask_readyq_maybe | confianza baja | callers 0xde80; no se distingue Swi vs Task; caller de arranque
0xC398 | sub_C398 -> hal_aon_rtc_ch0_cmp_irq_setup_maybe | confianza baja | callers 0x1001b4d0; registros exactos por confirmar; caller ROM 0x1001b4d0
0xC294 | sub_C294 -> app_cmd_set_clock_period_maybe | confianza media | callers 0xce2a; dispatch desde 0xce0c case 150; unidades del periodo por confirmar
0xC260 | sub_C260 -> hal_flash_write_protect_17_sectors_maybe | confianza media | callers 0x4d20; tabla en dword_C28C; modo 1 = write-protect segun driverlib; caller 0x4d20 (init)
0xC1F8 | sub_C1F8 -> app_nv_slot_clear_maybe | confianza baja | callers 0xbe72; los nombres graphics_get_buffer_* parecen FLIRT erroneos (devuelven direccion/tamano de slot); revisar
0xC08C | sub_C08C -> hal_spin_wait_flag_then_ack_maybe | confianza baja | callers 0x694c; objeto/flag por identificar; caller 0x694c
0xC054 | sub_C054 -> app_clock_start_by_state_maybe | confianza baja | callers 0x1696; handles en off_C078..C088 por identificar; caller 0x1696
0xC01C | sub_C01C -> app_time_accum_wrap_12h_maybe | confianza baja | callers 0x820a; estado y unidades por confirmar; caller 0x820a
0xBF3C | sub_BF3C -> app_cmd_stop_clock_sleep_maybe | confianza baja | callers 0x1452; parecido a app_cmd_sleep_ms_ret30_maybe (0xCC02); caller 0x1452
0xBECC | sub_BECC -> app_pkt_build_hdr_crc_maybe | confianza baja | callers 0x9398; formato del paquete por identificar; caller 0x9398
0xBE94 | sub_BE94 -> app_cfg_flush_to_flash_if_dirty_maybe | confianza media | callers 0x53c0; hermana de 0xCAD0/0xCA78; caller 0x53c0
0xBD00 | sub_BD00 -> ti_sysbios_family_arm_m3_Hwi_construct_checked_maybe | confianza media | callers 0xb666; envoltorio tipo Hwi_construct2/create estatico; caller 0xb666
0xA58C | sub_A58C -> app_nv_slots_release_unmasked_maybe | confianza baja | callers 0x2ca6,0x416e,0xa5f2; tabla de slots y semantica del flag por identificar
0x6338 | sub_6338 -> hal_periph_open_refcount_maybe | confianza baja | callers 0x8ca2,0x8d20; estilo SPI/UART_open de TI; tabla off_6400 (objeto,hwAttrs); callers 0x8ca2,0x8d20
0xD374 | sub_D374 -> app_hw_init_thunk | confianza media | callers 0x4d24; caller 0x4d24 (init, junto a 0x4d20/0x4d30)
0xB930 | sub_B930 -> hal_rf_core_regs_init_maybe | confianza baja | callers 0x1f4c; mapeo de periferico (0x4004xxxx) no confirmado; caller 0x1f4c
0xCB28 | sub_CB28 (saltado) | - | limites de funcion rotos: PUSH{R4,LR};MOVS R4,#3 continua en 0xCB2C (LDR R2,=0x20002B70); caller 0x4998; revisar/redefinir funcion
0xB8F4 | sub_B8F4 -> app_temp_comp_poly_27c_maybe | confianza baja | callers 0x2908; tabla en off_B92C+0x2EC por identificar (calibracion?); caller 0x2908
0xB838 | sub_B838 -> app_cfg_reload_copy18_post_event_maybe | confianza baja | callers 0xcf80; bloque y evento por identificar; caller 0xcf80
0xB7B8 | sub_B7B8 -> app_cmd_type_to_code_maybe | confianza baja | callers 0x1576; significado de los codigos 9,10,12,15,17,18 por identificar; caller 0x1576
0xB464 | sub_B464 -> app_cfg_periodic_save_check_maybe | confianza baja | callers 0x5e0e; contador/umbral por identificar; caller 0x5e0e
0xB3DC | sub_B3DC -> app_pkt_build_status_26b_maybe | confianza baja | callers 0x9380; semantica de campos por identificar; hermana de app_pkt_build_hdr_crc_maybe (0xBECC); caller 0x9380
0xB354 | sub_B354 -> app_pin_clock_state_init_maybe | confianza baja | callers 0xcf8c; pin y estado por identificar; caller 0xcf8c
0xB1B4 | sub_B1B4 -> hal_fn_tbl_wait_sample_maybe | confianza baja | callers 0x98d2; tablas de funciones (loc_160/loc_10C/loc_16C) por identificar; caller 0x98d2
0xB280 | sub_B280 (saltado) | - | limites de funcion rotos (JUMPOUT 0xB286), 6 bytes; caller ROM 0x1001715e; revisar/redefinir
0xB170 | sub_B170 -> app_rx_ctx_reset_start_clock30_maybe | confianza baja | callers 0x1900; mismo ctx que hal_ssi1_ext_rx_poll_read_pkt_maybe (0xB0E4); caller 0x1900
0xB12A | sub_B12A -> app_pkt_type_to_index_maybe | confianza baja | callers 0x168a; hermana de app_cmd_type_to_code_maybe (0xB7B8); significado del indice por identificar; caller 0x168a
0xAF7C | sub_AF7C -> app_rx_ctx_poll_retry_count_maybe | confianza baja | callers 0x1910; mismo ctx (+1 estado) que 0xB0E4/0xB170; semantica del estado 17 por identificar; caller 0x1910
0xAE90 | sub_AE90 -> ti_auto_init_copy_table_maybe | confianza media | callers 0x7676; tabla de handlers off_AED4; caller 0x7676 (arranque); si se confirma, renombrar a __TI_auto_init
0x8CFA | sub_8CFA -> crypto_aes_op4_single_block_maybe | confianza media | (key_blk,data,len,flag): si flag!=1 ret 1; abre crypto, aloca slot de clave, CRYPTO_ccm_param op=4, Crypto_Operations_noWait, copia resultado a data; 5 callers; hermana de 0x8C7C (op 5), probable encrypt vs decrypt
0x8C7C | sub_8C7C -> crypto_aes_op5_single_block_maybe | confianza media | Idem 0x8CFA pero op=5; 3 callers (0x299e,0x999e,0xa92a)
0x987C | sub_987C -> app_osc_switch_restart_clock_by_flag_maybe | confianza baja | (a1): si a1!=1 o vtbl[0](1)==1 -> hal_fn_tbl_wait_sample_maybe; si no hal_osc_switch_then_store_rtc_maybe, marca byte+216 y reinicia Clock con timeout 50/[global] si flag 0x20 libre; ret 0; 2 callers (0x31c0,0x32fe)
0x3378 | sub_3378 -> rf_tx_power_setup_from_rssi_maybe | confianza baja | (a1): calcula nivel (-10..21) desde medida (RSSI/temp?) y tablas, cachea resultado (u16 +cache) y escribe registros; parece ajuste de potencia TX/ganancia RF; 1 caller (0x3266)
0x47FC | sub_47FC -> epd_image_load_xor_verify_crc_maybe | confianza media | (dst,ctx,hdr): lee en trozos de 2048 B desde buffer (gfx_buffer_write_clamped), opcionalmente XOR con previo, acumula crc16_ccitt y compara con hdr+11; tamano=(width+7)/8*height de struct EPD (EPD_type 1/2); rellena ctx; ret 1 ok; 1 caller (0x421e)
0x4D18 | sub_4D18 -> app_init_sequence_maybe | confianza baja | Llama app_obj_create_and_init_via_vfn_maybe, hal_flash_write_protect_17_sectors_maybe y app_hw_init_thunk; inicializacion de arranque; Hex-Rays noreturn por artefacto; 1 caller (0x5de4)
0x4E50 | sub_4E50 -> epd_refresh_display_sequence_maybe | confianza media | Ejecuta listas de comandos EPD (tabla de indices terminada en 0xFF -> tabla de funciones), carga 2 buffers de imagen (6144 B) desde NV con gfx_buffer_write_clamped, Task_sleep(20000) condicional; ret 28 si magic de registro no coincide, 10 si bit2 de estado; 1 caller (0x7f3c)
0x54F8 | sub_54F8 -> nv_image_slot_write_chunk_maybe | confianza baja | (hdr,meta,offset,len): asigna slot libre (util_bitmask_find_free_slot_maybe), borra/reescribe cabecera de 2B y escribe datos en offset+6 con nv_file_write_maybe; si no hay slot postea Event 32 y ret 0; 1 caller (0x2e7e)
0x5710 | sub_5710 -> app_nv_image_table_rebuild_maybe | confianza baja | Recorre N slots NV leyendo cabeceras de 10 B con gfx_buffer_write_clamped; las validas (tipo 2, idx<=8) se copian a tabla de 10 B/entrada y se calcula tamano (w*h>>3)+6; invalidas -> app_flag_set_bit_maybe; termina con app_nv_slots_flush_pending_maybe; 1 caller (0xae2a)
0x5818 | sub_5818 -> app_image_header_handle_pkt_maybe | confianza baja | (pkt26): copia 26 B; si version(&0x1F) cambia, borra region app (hal_flash_erase_app_region_maybe) y resetea tablas; valida indice<=0x1770, marca bitmap, lee 20 B por cb y postea Event 0x2000 al completar; ret 20; 1 caller (0xda56)
0x5918 | sub_5918 -> epd_image_chunk_load_xor_crc_maybe | confianza media | (dst,ctx,hdr,off,len): variante por trozos de epd_image_load_xor_verify_crc_maybe (0x47FC): lee de NV en trozos de 2048, XOR condicional y crc16_ccitt acumulado; si EPD tipo 1 y modo!=1 error 26; 1 caller (0x2e5a)
0x5C00 | sub_5C00 -> app_blocks_nonzero_mask_build_maybe | confianza baja | (len,_,mask): para cada bloque de tamano global (multiplo de 8 bits) compara con buffer de ceros (check_bytes) y limpia/actualiza bit en mascara; decompilacion confusa; ret 1; 1 caller (0x92f0)
0x5CF0 | sub_5CF0 -> app_cfg_dedup_entries_save_maybe | confianza baja | Recorre N entradas de 7 B, valida CRC (check_crcs), deduplica palabras de 4 B en buffer local, rellena tabla 0x800 con 0xFE, guarda con app_cfg_save_with_crc_maybe y app_copy_mem_checkcrc_retry3_3072_maybe; 1 caller (0x16cc)
0x5FBC | sub_5FBC -> nv_image_slot_store_new_maybe | confianza baja | (hdr,meta): asigna slot libre y escribe cabecera + datos de imagen EPD ((w+7)/8*h) con nv_file_write_maybe, marca flag2 y flush; sin slot postea Event 32 y ret 0; hermana de nv_image_slot_write_chunk_maybe (0x54F8); 1 caller (0x4234)
0x640C | sub_640C -> rf_post_timed_cmd_rx_or_tx_maybe | confianza media | (mode,a2,a3,a4,a5,a6): rellena una de dos RF_Op globales (mode 2/3 -> una, otra si no) con buffers/params, startTime=RF_getCurrentTime()+40*a6 y llama RF_postCmd(handle global, prio normal); 1 caller (0x4fc0)
0x5A18 | sub_5A18 -> rf_post_cmd_mode_setup_chan_lookup_maybe | confianza baja | (mode,chan,a3,flag): RF_postCmd, ajusta 2 RF_Op globales segun mode, busca canal en tabla de 37x3 B (canales BLE?); 9 callers (0x40ee,0x450e,0x4fae,...)
0xADF8 | sub_ADF8 -> app_nv_state_reset_rebuild_maybe | confianza baja | sin args; llama util_bitmask_find_free_slot_maybe, memfill 0x2EE con 0xFE y app_nv_image_table_rebuild_maybe; caller 0xcf84 (tabla init)
0xADAC | sub_ADAC -> app_cfg_key16_update_flag_maybe | confianza baja | args 4 palabras = bloque 16 B; check_bytes vs cfg+2; ret 1; caller 0xcf94
0xAB84 | sub_AB84 -> app_cfg_load_validate_crc_retry3_maybe | confianza media | crc16_ccitt(0,buf+2,36)==u16 buf; 3 reintentos; ret 0 si algun campo clave es 0; hermana de app_copy_mem_checkcrc_retry3_maybe; caller 0xb800
0xB00E | sub_B00E -> app_pkt_copy_11b_post_event_10000_maybe | confianza baja | caller 0xb00c es un MOV (posible entrada de tabla/limite roto); ret 17
0xDD68 | sub_DD68 -> boot_trim_setup_canary_check_maybe | confianza baja | caller 0xb2a2 es BX R0 en sub_B0 (arranque); wrapper de 2 llamadas
0xACA6 | sub_ACA6 (saltado) -> - | confianza - | limites de funcion rotos: callers 0xaca4 (MOV R1,SP, dentro de app_cfg_crc16_compute_maybe) y 0x180; revisar/redefinir
0xA94C | sub_A94C -> app_minmax_track_run_cb_list_maybe | confianza baja | sin llamadas salientes directas; caller 0x71da; contadores min/max (+0x23/+0x24 de struct global) por identificar
0xA8F8 | sub_A8F8 -> app_aes_block16_inplace_maybe | confianza media | (buf16,a2,a3); op5 sin confirmar si enc o dec; caller 0x14a6
0xA9F4 | sub_A9F4 -> rf_run_schedule_cmd_mode_params_maybe | confianza baja | (mode,buf1,u16,buf2); hermana de rf_post_timed_cmd_rx_or_tx_maybe (0x640C) y rf_post_cmd_mode_setup_chan_lookup_maybe (0x5A18); caller 0x86ac
0xA744 | sub_A744 -> app_rf_set_chan0_then_sleep_maybe | confianza baja | callees: app_rf_send_pkt_repeat_maybe, set_freq_channel, Task_sleep, stop_timers; caller 0x5e72
0xA6EC | sub_A6EC -> app_pkt_build_cfg8_words_26b_maybe | confianza baja | (buf26); hermana de app_pkt_build_status_26b_maybe (0xB3DC); caller 0x9390
0xA694 | sub_A694 -> app_cmd_p_r_led_sem_post_maybe | confianza baja | a1 = comando; usa app_params_sanitize_maybe(1); caller 0xce22
0xA640 | sub_A640 -> app_event32_set_clock_period_maybe | confianza baja | (val,evt); caller 0xa63c es entrada de tabla/limite dudoso; callee app_cfg_save_with_crc_maybe aparece en xrefs
0xA4DC | sub_A4DC -> hal_pin_release_io_maybe | confianza media | (pinState,pin); estilo PIN_remove/PIN_close de TI-RTOS; caller 0xd4e8
0xA424 | sub_A424 -> hal_lookup_by_id_9_maybe | confianza baja | sin llamadas; caller en ROM 0x1001b942 (callback/ROM hook); semantica de ids por identificar
0x7270 | sub_7270 -> rf_rx_cmd_post_wait_mailbox_maybe | confianza baja | (a1 addr bswap32,mode,a3,a4,flag,timeout,len,out); post RF cmd + Mailbox_pend, memcpy a out; ret 0 ok/4 fallo; 8 callers (0xae76,0xb44e,0xbc00,...)
0x4F84 | sub_4F84 -> rf_rx_scan_collect_7b_entries_maybe | confianza baja | (a1,mode,timeout_ticks); tabla 7B x 800 (0x320) circular + contador; ret 6 timeout/4 error; hermana de rf_rx_cmd_post_wait_mailbox_maybe; 4 callers (0x1702,0x1722,0x178e,0x17a4)
0x8644 | sub_8644 -> rf_tx_pkt_with_crc16_maybe | confianza baja | (a1 selector 1/otro,a2,a3,a4); crc16_ccitt x2 + rf_run_schedule_cmd_mode_params_maybe; while(1) si bit1 del resultado=0; callers 0x1712,0x1794 (mismo contexto que rf_rx_scan_collect_7b_entries_maybe)
0x3FC8 | sub_3FC8 -> rf_tx_cfg_pkt_26b_repeat_maybe | confianza baja | (type,repeat_count); paquete 26 B (24 B + CRC16 x2) de config global; rf_run_cmd_3803_sync_maybe a2 veces; hermana de app_pkt_build_cfg8_words_26b_maybe/app_pkt_build_status_26b_maybe; callers 0x60d2,0x71e2
0xB0 | sub_B0 -> boot_c_int00_maybe | confianza baja | callees boot_trim_setup_canary_check_maybe, ti_auto_init_maybe, crt_call_main_noreturn_alt_maybe, System_exit; BX R4 computado rompe Hex-Rays; callers 0x22a,0x24a
0xD4D6 | sub_D4D6 -> hal_pin_release_all_in_mask_maybe | confianza media | itera bits (clz/rbit) de a1->mask y llama hal_pin_release_io_maybe; caller 0xb8e8
0xCF74 | sub_CF74 -> app_init_state_tables_and_pins_maybe | confianza baja | secuencia de 8 inits (copy_entries, epd_image_slot_table_init, cfg_reload, nv_state_reset, pin open, pin clock, key16 update); caller 0x4d28
0xAB34 | sub_AB34 -> app_slot_check_reset_state_maybe | confianza baja | sin callees; struct global con idx +3 (<8) y comprobacion v[idx+5]==idx; escribe flag/err=2; caller 0x9a92
0xAA44 | sub_AA44 -> app_mode_combo_validate_maybe | confianza baja | sin callees; nibble alto/bajo de byte global vs a1 in {1,3}; error -103 (0x99?) a global; caller 0x151c
0xA3C8 | sub_A3C8 -> rf_tx_cached_pkt_26b_maybe | confianza baja | version sin construir de rf_tx_cfg_pkt_26b_repeat_maybe; rf_run_cmd_3803_sync_maybe len 26; caller 0x94a6
0xA0D4 | sub_A0D4 -> app_pkt_build_8words_26b_maybe | confianza baja | (buf26); usa pkt_crc16_with_trailer_maybe; hermana de app_pkt_build_cfg8_words_26b_maybe (0xA6EC); caller 0x9388
0xA014 | sub_A014 -> app_params_load_validate_crc_retry3_maybe | confianza media | copy_bytes_A_to_B(0x1D400,21)+crc16_ccitt(19)+check_bytes vs 16 B cero; fallback app_params_defaults_init_maybe; caller 0xd382
0x9F4C | sub_9F4C -> epd_screen_config_globals_init_maybe | confianza media | setup_EPD_Screen(u16 cfg) y vuelca EPD_type, low_y, width ((w+7)&~7), height en globales; caller 0xd38e
0x9DBC | sub_9DBC -> gfx_crc16_chunked_update_maybe | confianza media | (u16 *crc,src_id,len,off); a2==200 -> relleno 0xFE sin leer; usa gfx_buffer_write_clamped (nombre heredado, parece lectura); caller 0xb324
0x9BC8 | sub_9BC8 -> app_temp_min_track_filter_maybe | confianza baja | callee real AONBatMonTemperatureGetDegC (el comentario Gepetto sobre CCM es erroneo); clamp -128, filtro exponencial con AON_RTC_SEC; caller 0x3318
0x93AC | sub_93AC -> app_cfg_tables_patch_nibble_maybe | confianza baja | magic 0x1820 en a1; 3 punteros +20/+24/+28 a tablas de 5 words; parchea bits16-19; sin callees; caller 0x35ae
0x99C0 | sub_99C0 -> app_threshold_hysteresis_flags_update_maybe | confianza baja | umbral=(reg>>16&0xF0)+448 vs valor global; set/clear bits 0 y 2 de flags global; sin callees; caller 0x64e6
0x9A90 | sub_9A90 -> app_slot_poll_post_event_8000_maybe | confianza baja | callees app_slot_check_reset_state_maybe, app_ringbuf_has_pending_maybe, app_clock_restart_scaled_alt_maybe, Event_post(0x8000); caller 0x5e92
0x9E84 | sub_9E84 -> app_cmd_0xC0_set_params_event_80_maybe | confianza baja | (cmd) cmd&0xE0==0xC0; callees app_cfg_set_params_and_load_maybe, app_clock_stop_global, Event_post(0x80); hermana de app_cmd_p_r_led_sem_post_maybe; caller 0xce26
0xAE44 | sub_AE44 -> rf_rx_cmd_26b_to_buf_maybe | confianza baja | wrapper de rf_rx_cmd_post_wait_mailbox_maybe len 0x1A, mode 1; caller 0x14ea
0xB310 | sub_B310 -> gfx_crc16_verify_stored_maybe | confianza baja | gfx_crc16_chunked_update_maybe + check_bytes 2B; error global=4; caller 0x88b8
0xB420 | sub_B420 -> rf_rx_cmd_26b_masked_addr_maybe | confianza baja | hermana de rf_rx_cmd_26b_to_buf_maybe; addr &0xFF00FFFF; caller 0x147c
0xBBD4 | sub_BBD4 -> rf_rx_cmd_26b_masked_addr_fixed_timeout_maybe | confianza baja | hermana de rf_rx_cmd_26b_to_buf_maybe; addr &0xFF00FFFF; caller 0x1596
0xBC10 | sub_BC10 -> rf_rx_cmd_6b_masked_addr_maybe | confianza baja | wrapper rf_rx_cmd_post_wait_mailbox_maybe len 6, timeout 400; caller 0x13ec
0xBE24 | sub_BE24 -> rf_rx_cmd_9b_cached_addr_maybe | confianza baja | wrapper rf_rx_cmd_post_wait_mailbox_maybe len 9, timeout 5100; caller 0x94be
0xBFAC | sub_BFAC -> rf_rx_cmd_26b_cached_addr_maybe | confianza baja | wrapper rf_rx_cmd_post_wait_mailbox_maybe len 0x1A; caller 0x15ae
0x1C8 | sub_1C8 -> boot_get_global_ptr_maybe | confianza baja | devuelve off_278; caller 0x1b0 (arranque, 4 B)
0x9508 | sub_9508 -> app_led_pattern_play_sem_abortable_maybe | confianza media | callees app_led_apply_mask_maybe, app_led_set_three_on_maybe, Semaphore_pend; caller 0xa0ba
0x9420 | sub_9420 -> rtc_aon_wakeup_event_arm_isr_hook_maybe | confianza baja | BASEPRI=32 critico; IntPendClear(0x14), AONEventMcuWakeUpSet(0,0x23); caller en ROM 0x1001b502 (hook)
0x9578 | sub_9578 -> app_pkt_build_bitmap_26b_maybe | confianza baja | (buf26); app_bitmap_collect_set_bits_maybe + pkt_crc16_with_trailer_maybe; hermana de app_pkt_build_8words_26b_maybe; caller 0x9368
0x60A4 | sub_60A4 -> app_event_flags_dispatch_maybe | confianza baja | a bitmask de eventos: bit3 LED+sleep 3s, bit0 tx cfg pkt, bit4 stop clock + Event_post 8, bit2 sanitize params + Semaphore_post, nibble alto set params + Event_post 0x80
0x682C | sub_682C -> rf_rx_cmd_6b_masked_addr_to_buf_maybe | confianza baja | RX cmd 6B con addr&0xFF00FFFF bswap, Mailbox_pend 400, copia 7B a a2; ret 0 ok/4 fallo
0x9334 | sub_9334 -> app_pkt_build_by_state_26b_maybe | confianza media | builder de paquete 26B segun estado global 9..20 (ack_mask, hdr_crc, bitmap, cfg8, 8words, status); ret 24 ok/16 estado invalido/17
0x8868 | sub_8868 -> app_nv_slot_prepare_and_load_cfg_maybe | confianza baja | reserva slot NV libre, escribe, ejecuta gfx cmds, carga cfg con CRC y verifica gfx crc; ret 1/0
0x98E8 | sub_98E8 -> app_params_62b_crc_valid_not_blank_maybe | confianza media | lee 62B de 0x1CEA0+176 con 3 reintentos CRC16; ret true si no coincide ni con constante ni con ceros
0x96C8 | sub_96C8 -> app_state_countdown_step_maybe | confianza baja | guarda a1 en contador; a1==0 stop clock + Event_post 8; a1==1 led0 off + sleep 3000
0x7AB4 | sub_7AB4 -> app_cfg_blob_validate_and_scan_maybe | confianza baja | copia cabecera, valida CRC (ret 15), para clock, recorre entradas de 4B comparando con constantes; ret 36
0x9954 | sub_9954 -> app_aes_decrypt_block16_by_key_sel_maybe | confianza media | elige clave de 17B segun selector (0/2,4/3) y llama crypto_aes_op5_single_block_maybe sobre 16B in-place; ret 1 ok
0x97A4 | sub_97A4 -> app_crypto_try_acquire_power_maybe | confianza baja | seccion critica Hwi para tomar flag de reserva; power_set_constraint(2)+dependency(14); ret 0/1
0x9810 | sub_9810 -> app_pkt_type_matches_state_maybe | confianza media | mapea bits altos (&0xE0) de byte 4 del paquete a codigo de estado 9..17 y compara con estado global
0xACA6 | sub_ACA6 -> app_copy_mem_checkcrc_retry3_stub_maybe | confianza baja | decompilacion rota (POP PC, entrada solapada en 0xaca4); llama app_copy_mem_checkcrc_retry3_maybe
0x8B7C | sub_8B7C -> app_state_reset_defaults_and_post_events_maybe | confianza baja | defaults params, recarga bloques 21 y 18 con CRC, rellena 0xFE, 3x Event_post(0x20000), reinicia clock; noreturn aparente
0x797C | sub_797C -> rf_cpe_int_handler_dispatch_cmdq_maybe | confianza media | lee/limpia CPE int flags, reanuda cola de comandos RF (doorbell/Q_peek/dispatch) y hace Swi_or segun flags
0x6F9C | sub_6F9C -> app_rx_cmd_wait_slot_sem_long_maybe | confianza baja | comprueba bit de mascara de slot, nibble lookups, espera Semaphore con timeout 1000*t (t>0x320 ajustado); ret 36/8
0x6D70 | sub_6D70 -> app_rx_cmd_wait_slot_sem_short_maybe | confianza baja | hermana de app_rx_cmd_wait_slot_sem_long_maybe, umbral 800, ret 36/4
0xA190 | sub_A190 -> power_op_dispatch_by_sel_maybe | confianza baja | a1 selector 1/2/3; 6 callers (0x4c4a,0x8a14,0x8a54,0x8a64,0xb9c2,0xb9d2)
0x9494 | sub_9494 -> app_rf_tx_rx_retry_pkt9_handshake_maybe | confianza media | caller 0x2c3a; reintentos con contador global saturado
0xB7F8 | sub_B7F8 -> app_cfg_init_load_or_restore_maybe | confianza media | callee check_crc_msg_from_0x1ff50/copy_flashmem; caller 0xd37e
0x4404 | sub_4404 -> epd_rf_send_screen_cfg_pkt_repeat_maybe | confianza media | (byte,num); caller 0x71f0; usa EPD_Screen_config
0x51C8 | sub_51C8 -> app_gfx_tlv_cfg_apply_maybe | confianza media | (buffer_id, offset) ret len+5; sin callers directos (puntero de funcion?)
0x6CB4 | sub_6CB4 -> app_rx_pkt_cmd_handle_maybe | confianza baja | ret 36; sin callers directos, hermana de app_rx_cmd_wait_slot_*
0x78E0 | sub_78E0 -> app_rx_slot_match_mask_update_maybe | confianza baja | sin callers directos
0x7C84 | sub_7C84 -> app_rx_pkt_state_transition_maybe | confianza baja | ret 22/17; callee app_pkt_type_matches_state_maybe
0x7F7C | sub_7F7C -> ti_sysbios_knl_Clock_workFunc_maybe | confianza media | patron tipico SYS/BIOS Clock_workFunc
0x77A8 | sub_77A8 -> ti_sysbios_family_timer_start_oneshot_maybe | confianza baja | sin callers directos; (obj, params)
0x2C7C | sub_2C7C -> app_img_chunked_rx_store_to_nv_maybe | confianza media | (buffer_id, off) ret len+5 / -1; hermana de 0x414C (imagen de un solo bloque)
0x414C | sub_414C -> app_img_single_rx_store_to_nv_maybe | confianza media | (buffer_id, off); hermana de app_img_chunked_rx_store_to_nv_maybe
0x3CAC | sub_3CAC -> app_rx_pkt_store_chunk20b_to_nv_maybe | confianza baja | mucho estado global; sin callers directos
0x5608 | sub_5608 -> rf_cpe_int_handler_dispatch_cmdq_v2_maybe | confianza media | muy parecida a rf_cpe_int_handler_dispatch_cmdq_maybe (0x797C); posible variante/otra instancia
0x68F4 | sub_68F4 -> hal_aux_adc_sample_read_maybe | confianza baja | (handle, uint16 *out); usa get_temperature_offset/format_temperature
0x4BDC | sub_4BDC -> app_clocks_power_init_once_maybe | confianza baja | 3 callers (0x35d2,0x3e46,0xd76e); construye 3 clocks, DDI16BitfieldWrite, power_set_constraint_maybe
0xB9A8 | sub_B9A8 -> app_hf_osc_calibrate_notify_maybe | confianza baja | callers 1; callees hal_hf_osc_rtc_calibrate_maybe, app_event_listener_dispatch_maybe(16), Hwi disable/restore
0xB280 | sub_B280 -> reset_handler | confianza alta | vector[1]=0xB281 (tabla de vectores); inicializa SP y sigue al arranque C
0x71BC | sub_71BC -> app_rf_adv_burst_or_sync_step_maybe | confianza baja | 1 caller; callees app_rf_send_pkt_repeat_maybe, app_rf_send_block_pkt26_maybe, rf_cmdq_idle_stop_timers_maybe, epd_rf_send_screen_cfg_pkt_repeat_maybe
0x313C | sub_313C -> power_enter_standby_sequence_maybe | confianza media | 1 caller; 20 callees (app_event_listener_dispatch_maybe 1/4/8/32, app_osc_switch_restart_clock_by_flag_maybe, rf_tx_power_setup_from_rssi_maybe); vtable de power
0x2980 | sub_2980 -> app_rx_pkt_cmd_dispatch_aes_auth_maybe | confianza baja | 1 caller 0x19e4; callees crypto_aes_op4/op5_single_block_maybe, check_bytes, app_pkt_build_crc16_maybe, app_pkt26_params_handle_maybe; switch de tipos 0,2,8,129..
0x1EC64 | sub_1EC64 -> ext_flash_read_data | confianza alta | (addr, buf, len); callees ext_flash_wait_wip_clear, hal_ssi0_*; pin EPD_POWER como CS
0x1EAA8 | sub_1EAA8 -> ext_flash_erase_range_4k | confianza alta | (addr, len); sin callers directos; ret 1 OK
0x1E87E | sub_1E87E -> ext_flash_write_data | confianza alta | (addr, buf, len); ret 1 OK
0x1E804 | sub_1E804 -> memset_zero_aligned | confianza alta | funcion de libreria compilador (__aeabi_memclr)
0x1E9D8 | sub_1E9D8 -> lz_decompress_flagbits_maybe | confianza media | sin callers directos; algoritmo reconocible pero no identificado (LZ propio/variante)
0x1E1CA | sub_1E1CA -> hal_board_gpio_pins_init_maybe | confianza media | sin callers directos; muchas llamadas hal_gpio_set_output_level/hal_ioc_set_input_pull_maybe
0x1F2C0 | sub_1F2C0 -> tlv_payload_copy_to_buf | confianza media | (tlv*, dst); sin callers directos (puntero de funcion)
0x1F300 | sub_1F300 -> tlv_payload_len_memclr | confianza media | (tlv*, dst); sin callers directos (puntero de funcion)
0x1F264 | sub_1F264 -> crt_c_int00_boot_maybe | confianza media | sin callers; secuencia boot -> cinit -> main -> exit; revisar si es el reset handler
0x3584 | sub_3584 -> drv_instance_construct_sem_clocks_maybe | confianza baja | (obj, hwattrs, ?, params) ret obj/0/2; 2 callers 0x8806,0x9670
0x3E3C | sub_3E3C -> pin_init | confianza media | 1 caller 0xd776; patron PINCC26XX_setIoCfg + power_set_dependency(9)
0x18C4 | sub_18C4 -> app_rx_ctx_state_poll_loop_maybe | confianza baja | 1 caller 0x5e36; callees hal_ssi_master_init_maybe, app_rx_ctx_*
0x7B50 | sub_7B50 -> rf_rat_channel_irq_cb_dispatch_maybe | confianza baja | sin callers directos; RF_releasePowerConstraint(RAT)
0x86D0 | sub_86D0 -> hal_aux_adc_open_maybe | confianza baja | (handle, params,..) ret handle/0; sin callers; hermana de hal_aux_adc_sample_read_maybe
0x9A28 | sub_9A28 -> lz_decompress_flagbits_v2_maybe | confianza media | (src,dst); sin callers; variante de lz_decompress_flagbits_maybe (0x1E9D8)
0xA134 | sub_A134 -> power_rcosc_cal_wait_edge_maybe | confianza baja | sin callers
0x8AFC | sub_8AFC -> app_cfg_pkt_crc_verify_clear_b_maybe | confianza baja | (a1..a4) ret 5; sin callers; gemela de 0x8A7C
0x8A7C | sub_8A7C -> app_cfg_pkt_crc_verify_clear_a_maybe | confianza baja | (a1..a4) ret 5; sin callers; gemela de 0x8AFC
0x8E70 | sub_8E70 -> app_cfg_pkt_store_validate_crc_maybe | confianza media | (buf_id, off) ret 37; sin callers (puntero de funcion), mismo patron que 0x51C8
0x89F8 | sub_89F8 -> power_hf_osc_cal_clock_restart_maybe | confianza baja | sin callers; gemela de app_hf_osc_calibrate_notify_maybe (0xB9A8)
0x1D8 | sub_1D8 -> boot_pre_init_dispatch_maybe | confianza baja | 1 ref 0x1EEF6 (dato); nombre de callee dudoso
0x85B8 | sub_85B8 -> power_osc_src_switch_wait_maybe | confianza baja | sin callers
0x8F68 | sub_8F68 -> app_rx_wait_sem_timeout_by_len_maybe | confianza baja | (pkt*) sin callers; hermana de app_rx_pkt_cmd_handle_maybe (ret 36)
0x9C90 | sub_9C90 -> app_cfg_pkt_store17b_validate_crc_maybe | confianza media | (buf_id, off) ret 20; sin callers (puntero de funcion), mismo patron que 0x8E70
0x9658 | sub_9658 -> app_rf_open_radio_cfg_a_maybe | confianza baja | abre instancia RF con cfg por defecto, postCmd, mux pines 0x1C/0x1D; 2 callers 0xd53e,0xdd4a
0x87E0 | sub_87E0 -> app_rf_open_radio_cfg_b_maybe | confianza baja | variante de 0x9658 con pin extra 0x11; 1 caller 0xd548
0xD76C | sub_D76C -> board_init_clocks_pins_halt_on_fail_maybe | confianza media | (a1..a4) llama app_clocks_power_init_once_maybe + pin_init; bucle infinito si falla; 1 caller 0xc470
0x266C | sub_266C -> power_rcosc_calib_state_step_maybe | confianza baja | máquina de estados (loc_E2: 0/1/2) calibración RCOSC con compensación de temperatura; sin callers (ptr de función)
0x64E0 | sub_64E0 -> power_idle_policy_enter_standby_maybe | confianza baja | decide standby: Clock timeout + power_enter_standby_sequence_maybe(1), flags de app_global_u32_get_maybe; sin callers (ptr)
0x91CC | sub_91CC -> app_rx_params_pkt_copy_post_event_maybe | confianza baja | (a1,a2) lee 0x1E bytes con gfx_buffer_write_clamped, copia 0x14 a global y Event_post(128); ret len+3; sin callers (ptr)
0xA35C | sub_A35C -> ti_sysbios_heaps_HeapMem_Module_startup_maybe | confianza media | inicializa cada HeapMem (align, buf, size) en arranque SYS/BIOS; sin callers (ptr de tabla de startup)
0xAAE4 | sub_AAE4 -> app_rx_cfg21_pkt_store_crc_maybe | confianza baja | (a1,a2) copia 0x15 bytes, crc16_ccitt sobre 19, app_cfg_block21_load_with_crc_retry_maybe; ret len+3; sin callers (ptr)
0xA5E4 | sub_A5E4 -> app_rx_slots_release_pkt_handle_maybe | confianza baja | (a1..a4) lee 5 bytes, app_nv_slots_release_unmasked_maybe(mask), Event_post(128) si estado!=1; ret 5; sin callers (ptr)
0xAD60 | sub_AD60 -> app_listener_evt4_clock_stop_standby_maybe | confianza baja | (evt) si evt==4 y condición temporal: Clock_stop, power_set_constraint(5), Swi_or(4); ret 0; sin callers (listener ptr)
0xB1F8 | sub_B1F8 -> app_swi_trigger_bit_dispatch_maybe | confianza media | Swi_getTrigger y llama callback por cada bit activo en tabla de handlers; sin callers (función de Swi)
0xAA94 | sub_AA94 -> app_rx_state_retry_event_post_maybe | confianza baja | si estado==1 Event_post(2048) con contador de reintentos >3; estados 3..6 marcan flag; sin callers (ptr)
0xEE | sub_EE -> boot_stub_wrapper_flag_toggle_call_maybe | confianza baja | stub en vectores/boot: según flags de estructura marca bit 0x20, llama a fn indirecta y restaura; sin callers
0xBCC4 | sub_BCC4 -> app_rx_wait_sem_timeout_from_pkt_maybe | confianza baja | (pkt*) copia 8 bytes, timeout=len*1000, Semaphore_pend; ret 36 timeout / 31 ok; sin callers; hermana de app_rx_wait_sem_timeout_by_len_maybe (0x8F68)
0x128 | sub_128 -> boot_stub_post_call_adjust_field_maybe | confianza baja | llama fn indirecta, si ret==2 y condiciones ajusta campo u16 (+6); sin callers
0xBB5C | sub_BB5C -> app_evt2048_post_sem_pin13_on_maybe | confianza baja | si flag==0: Event_post(2048), Semaphore_post, app_pin13_enable_set_maybe(1), contador++; sin callers (ptr)
0xC2C8 | sub_C2C8 -> app_clock_cb_state_event_post_or_stop_maybe | confianza baja | callback de Clock: estado 1 -> Event_post(0x1000), 2 -> Clock_stop, otro -> Event_post(4); sin callers (ptr)
0xC71C | sub_C71C -> app_led_task_pattern_loop | confianza media | tarea infinita: Semaphore_pend, LEDs on, rota patrón de LED, off; sin callers (task entry)
0xD530 | sub_D530 -> app_rf_reopen_by_mode | confianza media | Cierra RF y reabre con cfg_b si mode==2||3, si no cfg_a. sin callers directos salvo indicacion
0xDD44 | sub_DD44 -> app_rf_rx_queue_init_and_open_cfg_a_maybe | confianza baja | Inicializa cola RX RF y abre radio con cfg_a. sin callers directos salvo indicacion
0xDD2C | sub_DD2C -> app_pkt_zero_payload_maybe | confianza baja | Rellena con 0 dst, longitud = campo u32 en pkt+3. sin callers directos salvo indicacion
0xDC72 | sub_DC72 -> app_pkt_copy_payload_maybe | confianza baja | Copia a dst el payload (pkt+7), longitud = campo u32 en pkt+3. sin callers directos salvo indicacion
0xDA54 | sub_DA54 -> app_image_header_pkt_handle_ret17_maybe | confianza baja | Llama app_image_header_handle_pkt_maybe, escribe 12 en global y devuelve 17. sin callers directos salvo indicacion
0xD988 | sub_D988 -> app_boot_thread_type_main_if_flag_maybe | confianza baja | Si ctx+12==0x10000: reset de global y BIOS_setThreadType(Main). sin callers directos salvo indicacion
0xD904 | sub_D904 -> app_refcount_dec_call_on_zero_maybe | confianza baja | Decrementa contador en struct global y, si llega a 0, llama a puntero de funcion. sin callers directos salvo indicacion
0xD7FC | sub_D7FC -> hal_rfc_pwr_nonbuf_enable_set_maybe | confianza media | Escribe 0x7FF (enable==1) o 0 en RFC_PWR NONBUF; ret 0. sin callers directos salvo indicacion
0xD7E4 | sub_D7E4 -> app_call_optional_hook_if_flag_maybe | confianza baja | Si flag byte != 0 y hook != NULL, invoca hook. sin callers directos salvo indicacion
0xD710 | sub_D710 -> app_counter_inc_event8_post_maybe | confianza baja | Incrementa contador global y Event_post(mask 8). sin callers directos salvo indicacion
0xD64C | sub_D64C -> app_rf_release_cmdq_constraint_if_idle_maybe | confianza media | Si dos indices i16 (cola) coinciden, RF_releasePowerConstraint(RF_PowerConstraintCmdQ). sin callers directos salvo indicacion
0xD5A4 | sub_D5A4 -> app_swi_or_after_store_maybe | confianza baja | Copia un valor global y hace Swi_or sobre un Swi. sin callers directos salvo indicacion
0xD43C | sub_D43C -> sys_clock_tick_flag_dispatch_maybe | confianza baja | Marca flag=1 y llama a funcion indirecta de struct global (tick); relacionada con sys_clock_tick_log_and_dispatch_maybe. sin callers directos salvo indicacion
0xD3B4 | sub_D3B4 -> app_event2_post_and_sem_post | confianza media | Event_post(mask 2) seguido de Semaphore_post. sin callers directos salvo indicacion
0xD334 | sub_D334 -> app_mailbox_post_cmd1_sub2_maybe | confianza baja | Compone mensaje {1, byte 2, a3.., a4} y Mailbox_post con timeout infinito. sin callers directos salvo indicacion
0xC46E | sub_C46E -> app_main_init_and_start_bios | confianza media | main: init clocks/pins, constraints, RF queue, tasks y BIOS_start; llamado desde crt_call_main_noreturn_alt_maybe (0xD8CC)
0x69B8 | sub_69B8 -> app_rf_rx_cfg_pkt_apply_and_run_maybe | confianza baja | (a1,a2) compara a2[5] con canal global, copia 18 bytes, rf_post_cmd_mode_setup_chan_lookup_maybe y rf_run_cmd_3803_sync_maybe; reabre RF si falla; caller 0x1468 sub_1330 (ptr)
0x1F222 | sub_1F222 -> app_global_ptr_prev_slot_set_maybe | confianza baja | escribe a1 en *(ptr-1) del puntero global off_1F22C; sin callers
0x1F21C | sub_1F21C -> app_global_ptr_slot_set_maybe | confianza baja | escribe a1 en *off_1F22C; sin callers; hermana de 0x1F222
0xDEA4 | sub_DEA4 -> app_stub_ret36_a_maybe | confianza baja | stub devuelve 36 (probable código de error/timeout); sin callers (ptr de tabla)
0xDEA0 | sub_DEA0 -> app_stub_ret36_b_maybe | confianza baja | stub devuelve 36; sin callers (ptr de tabla)
0xDE9C | sub_DE9C -> app_stub_ret36_c_maybe | confianza baja | stub devuelve 36; sin callers (ptr de tabla)
0xDE8C | sub_DE8C -> app_stub_ret0_maybe | confianza baja | stub devuelve 0; sin callers (ptr de tabla)
0xDDCC | sub_DDCC -> app_stub_ret_minus1_maybe | confianza baja | stub devuelve -1; sin callers (ptr de tabla)
0xDDC6 | sub_DDC6 -> app_busy_flags_clear_7_ret_maybe | confianza baja | llama app_busy_flags_clear_and_notify_maybe(7) y devuelve su resultado; sin callers (ptr)
0xDDA8 | sub_DDA8 -> app_stub_ret_minus2_maybe | confianza baja | stub devuelve -2; sin callers (ptr de tabla)
0xDDA0 | sub_DDA0 -> app_ctx_clear_byte8_ret0_maybe | confianza baja | (a1,a2,a3) pone a 0 el byte +8 de *a3; ret 0; sin callers (ptr)
0xDD98 | sub_DD98 -> app_ctx_clear_ptr_field4_maybe | confianza baja | (a1) pone a 0 el byte apuntado por a1+4; sin callers (ptr)
0xDD88 | sub_DD88 -> app_ctx_clear_field4_byte16_maybe | confianza baja | (a1) pone a 0 el byte +16 de la estructura apuntada por a1+4; sin callers (ptr)
0xDD20 | sub_DD20 -> app_global_flag_set_ret1_maybe | confianza baja | pone global byte/word=1 y ret 1; sin callers (ptr); hermana de 0xDD14
0xB238 | sub_B238 -> app_rf_release_power_constraint_src0_maybe | confianza media | Wrapper: RF_releasePowerConstraint(src 0). sin callers directos salvo indicacion
0xABD0 | sub_ABD0 -> app_led_apply_mask_zero_maybe | confianza baja | Llama app_led_apply_mask_maybe(0) (apaga LEDs?). sin callers directos salvo indicacion
0xDD14 | sub_DD14 -> app_global_flag_clear_ret0_maybe | confianza baja | Pone a 0 global byte (0x20004107) y devuelve 0. sin callers directos salvo indicacion
0xDCC8 | sub_DCC8 -> app_stub_ret0_d_maybe | confianza baja | Stub devuelve 0 (ptr de tabla). sin callers directos salvo indicacion
0xDCBC | sub_DCBC -> app_stub_ret0_e_maybe | confianza baja | Stub devuelve 0 (ptr de tabla). sin callers directos salvo indicacion
0xDC38 | sub_DC38 -> app_event8_post_a_maybe | confianza baja | Event_post(*0x20000218, mask 8). sin callers directos salvo indicacion
0xDBF8 | sub_DBF8 -> app_event8_post_b_maybe | confianza baja | Event_post(*0x20000218, mask 8); gemela. sin callers directos salvo indicacion
0xDBE8 | sub_DBE8 -> app_event8_post_c_maybe | confianza baja | Event_post(*0x20000218, mask 8); gemela. sin callers directos salvo indicacion
0xD414 | sub_D414 -> sys_rtsgate_enter_noreturn_maybe | confianza baja | Llama BIOS_RtsGateProxy_enter; decompilación noreturn dudosa. sin callers directos salvo indicacion
0xCF9C | sub_CF9C -> hal_crypto_isr_clear_and_sem_post_maybe | confianza media | ISR-like: CRYPTO_IRQCLR=3, limpia IRQ y Semaphore_post en ctx+100. sin callers directos salvo indicacion
0xCDE4 | sub_CDE4 -> app_evt32_post_cmd13_ret17_maybe | confianza baja | Guarda byte a1[5], global=13, Event_post(mask 32), ret 17. sin callers directos salvo indicacion
0xC65C | sub_C65C -> app_evt128_post_and_flags_maybe | confianza baja | Copia campo idx2->idx3, Event_post(mask 128), flags=0/1, ret 1. sin callers directos salvo indicacion
0xC62C | sub_C62C -> app_rf_swi_or_hwi_post_maybe | confianza baja | Si cond: Swi_or; si no RF_setPowerConstraint(1) y Hwi_post(0x19). sin callers directos salvo indicacion
0x288 | sub_288 -> sys_thunk_c4_loop_until_zero_maybe | confianza baja | Bucle: llama thunk (off_C4) hasta que *global==0. sin callers directos salvo indicacion
0x70 | sub_70 -> sys_thunk_6c_loop_until_zero_maybe | confianza baja | Bucle: llama thunk (off_6C) hasta que *global==0; hermana de 0x288. sin callers directos salvo indicacion
0x1330 | sub_1330 -> app_proto_state_machine_maybe | confianza media | State machine sobre a1[3]: RX/TX RF, validación CRC, mapeo de estados y relojes; llamado desde 0x81D0.
0x81D0 | sub_81D0 -> app_state_advance_and_run_proto_maybe | confianza baja | Según id de estado (7/25/28) elige siguiente estado, para Clock, actualiza tiempo y llama app_proto_state_machine_maybe.
0x4948 | sub_4948 -> app_ota_image_verify_or_halt_maybe | confianza media | Lee cabecera en 0xF000, CRC16 + MD5 sobre imagen; si falla borra región y halt.
0x5DE0 | sub_5DE0 -> app_main_task_entry_maybe | confianza media | Cuerpo de la tarea principal: init, bucle de eventos/semáforo, cfg save, RF.
0xCB28 | sub_CB28 -> app_cfg_load_1D000_retry3_maybe | confianza baja | Fragmento: copy_mem_and_checkcrc(0x1D000,0x600,..,0x13) con 3 reintentos; ret 0/1. Solapado con 0xCB2C.
0xC8 | sub_C8 -> rf_patch_cfg_block19_fixup_maybe | confianza baja | Parche en región baja: llama app_cfg_block19_load_with_crc_retry_maybe y ajusta campo si ret==2.
0x154 | sub_154 -> rf_patch_pop_fragment_call_maybe | confianza baja | Parche: llama util_pop_fragment_AD52_maybe según bits de byte en 0x21000197.
0x178 | sub_178 -> rf_patch_copy_mem_crc_flag_maybe | confianza baja | Parche: llama app_copy_mem_checkcrc_retry3_stub_maybe y actualiza flags en 0x21000197.
VERIFY 0xC7BC | app_sched_lock_clear_hooks_maybe -> app_sched_lock_clear_hooks_maybe | confianza baja | hook llamado desde 40 funciones ROM; propósito sin confirmar, callees _maybe
VERIFY 0xAD14 | hal_ssi1_xfer_byte_drain_rx_maybe -> hal_ssi1_xfer_byte_drain_rx_maybe | confianza baja | callees SSI1 aún _maybe
VERIFY 0xC78C | app_map_id_to_state_maybe -> app_map_id_to_state_maybe | confianza baja | falta significado de IDs 7/25/28
VERIFY 0xCE5C | app_led_set_three_on_maybe -> app_led_set_three_on_maybe | confianza baja | falta identificar canales LED 1/14/0
VERIFY 0xBE5C | app_nv_slots_flush_pending_maybe -> app_nv_slots_flush_pending_maybe | confianza media | depende de app_nv_slot_clear_maybe sin resolver
VERIFY 0xC7BC | app_sched_lock_clear_hooks_maybe -> app_sched_disable_enter_lowconf | confianza baja | Swi/Task disable + setThreadType(Main) + 2 setters de globales; 40 callers stack; falta identificar off_DA8C y el par de salida
VERIFY 0xAD14 | hal_ssi1_xfer_byte_drain_rx_maybe -> hal_ssi1_xfer_byte_drain_rx_lowconf | confianza baja | callers y callees siguen _maybe; falta resolver tx_byte_wait / rx_fifo_try_read
VERIFY 0xC78C | app_map_id_to_state_maybe -> app_map_id_to_state_lowconf | confianza baja | ids 7/25/28 sin semantica; callers _maybe
VERIFY 0xCE5C | app_led_set_three_on_maybe -> app_led_set_three_on_lowconf | confianza baja | falta identificar canales LED 1/14/0
VERIFY 0xBE5C | app_nv_slots_flush_pending_maybe -> app_nv_slots_flush_pending_lowconf | confianza media-baja | depende de app_nv_slot_clear_maybe sin resolver
VERIFY 0x9154 | rf_cmdq_idle_stop_timers_maybe -> rf_cmdq_idle_stop_timers | confianza media | para Clocks y libera RF_PowerConstraintCmdQ si cola vacia
VERIFY 0xd5dc | pkt_crc16_with_trailer_maybe -> pkt_crc16_ccitt_then_g4 | confianza media | CRC16 continuado con 4 bytes de buffer RAM global 0x200029f6; rol de esos bytes sin resolver
VERIFY 0xbc4c | app_cfg_save_with_crc_maybe -> app_cfg_save_with_crc | confianza alta | CRC16 de 36 B de config + escritura a flash con 3 reintentos
VERIFY 0x7270 | rf_rx_cmd_post_wait_mailbox_maybe -> rf_rx_cmd_post_wait_mailbox | confianza media | postea cmd RX, Mailbox_pend, copia a7 bytes si estado==3; args a1-a3 sin confirmar
VERIFY 0x5a18 | rf_post_cmd_mode_setup_chan_lookup_maybe -> rf_post_cmd_mode_setup_chan_lookup_lowconf | confianza baja | falta significado de mode 0/2/3, struct RF_Op modificada y tabla canal->valor (37x3 B)
VERIFY 0x1f0f4 | hal_ssi0_write_buf_drain_rx_maybe -> hal_ssi0_write_buf_drain_rx | confianza alta | escribe n bytes SSI0 y drena RX; usada por ext_flash_*
VERIFY 0xda90 | app_flag_set_bit_maybe -> app_nv_slot_pending_set | confianza media | set-bit en mascara 0x20003fbc cuyo consumidor es app_nv_slots_flush_pending_lowconf
VERIFY 0xd9b4 | hal_gpio_dio4_clear_then_delay_maybe -> hal_gpio_dio4_clear_then_delay | confianza alta | DOUTCLR DIO4 + delay 1000; rol CS de SSI1 no confirmado
VERIFY 0xc128 | power_release_constraint_maybe -> Power_releaseConstraint | confianza alta | decrementa contador y limpia bit de mascara con Hwi off
VERIFY 0xacc4 | util_bitmask_find_free_slot_maybe -> util_bitmask_find_free_slot | confianza media | busqueda circular de bit libre; mascara probable de slots NV
VERIFY 0xd49a | hal_ssi1_cmd80_write_buf_maybe -> hal_ssi1_cmd80_write_buf_lowconf | confianza baja | CS(DIO4) bajo, envia byte 0x80 y luego buf/len por SSI1, sube CS. Falta: callee hal_ssi1_write_buf_maybe sin resolver y identificar el periferico SPI (significado de cmd 0x80)
VERIFY 0x9d58 | nv_file_write_maybe -> nv_file_write_lowconf | confianza baja | Escritura (handle,off,src)->len: limita len con get_validated_buffer_capacity, calcula direccion base y llama util_for_each_4k_chunk con callback; marca flag dirty (bit0). Falta: callees get_graphics_buffer/graphics_get_buffer_unknown con nombres dudosos, callback cb no revisado, no confirmado que sea NV/flash
VERIFY 0x1f140 | hal_ioc_set_input_pull_maybe -> hal_ioc_set_input_pull | confianza alta | IOCFG[R0] = IE(0x20000000) | (R1 ? IOC_IOPULL_UP 0x4000 : IOC_IOPULL_DOWN 0x2000); base 0x60081000-8 alias, coincide con driverlib IOC; unico caller hal_board_gpio_pins_init
VERIFY 0xdcf0 | app_state_byte_get_maybe -> app_state_byte_get_lowconf | confianza baja | Devuelve byte g_state[0xEF+idx] (base simbolo 'list'). Falta: significado del array/offset 0xEF y de los indices usados por los callers (power_enter_standby_sequence_maybe)
VERIFY 0xdaa4 | app_flag2_set_bit_maybe -> app_flag2_set_bit_lowconf | confianza baja | dword_20003FB8 |= (1<<R0). Operacion segura; falta el significado del bitfield (se llama desde rutinas de slot NV/rx), no se ha mapeado cada bit
VERIFY 0xd194 | app_clock_restart_with_timeout_maybe -> app_clock_restart_with_timeout | confianza alta | Clock_stop(g_app_clock); Clock_setTimeout(g_app_clock, R0); Clock_start(g_app_clock) con anclas SYS/BIOS. Nota: el limite de funcion en el IDB (0xd1aa) esta truncado, el codigo sigue hasta 0xd1b0
VERIFY 0xb398 | app_event_listener_dispatch_maybe -> power_notify_clients | confianza media | Recorre lista enlazada de clientes (obj: link 8B, eventTypes@+8, notifyFxn@+0xC, clientArg@+0x10); si mask&eventTypes llama notifyFxn(mask,0,clientArg), devuelve -1 si algun cb != 0, 0 si no. Coincide con Power_NotifyObj/Power_notify del SDK; callers todos de power/HF-osc
VERIFY 0xd614 | app_state_reset_maybe -> app_state_reset_lowconf | confianza baja | memfill(byte_20002BEC,0,8); byte_20004105=0x15. Falta: significado de 0x15 (estado idle/inicial?) y del bloque de 8 bytes; todos los callers siguen en _maybe
VERIFY 0xcfe4 | hal_ssi1_cmd_write_reg_maybe -> hal_ssi1_cmd_write_reg_lowconf | confianza baja | CS(DIO4) bajo, delay 100, envia (reg&0xF) y val por SSI1, sube CS. Patron de escritura de registro SPI; falta identificar el periferico (reg&0xF sin bit de comando) y resolver callee hal_ssi1_xfer_byte_drain_rx_lowconf
VERIFY 0xc43c | hal_ssi1_cmd_read_bytes_maybe -> hal_ssi1_cmd_read_bytes_lowconf | confianza baja | CS(DIO4) bajo, delay 100, envia 0x60|((addr>>8)&3) y addr&0xFF por SSI1, lee len bytes a buf con hal_rx_read_bytes_maybe, sube CS. Lectura SPI con direccion de 10 bits; falta resolver callees (_maybe/_lowconf) e identificar el chip
VERIFY 0xA79C | app_clock_set_mode_timeout_maybe -> app_clock_set_mode_timeout | confianza media | Hwi_disable, Clock_stop, periodo segun mode (1->0, 2->100000/g), setTimeout(5000*n), Clock_start; semantica de mode sin confirmar (callers aun _maybe)
VERIFY 0xA190 | power_op_dispatch_by_sel_maybe -> power_op_dispatch_by_sel_lowconf | confianza baja | Dispatcher por selector (1: construye clock+Hwi 44, 2: crypto acquire power, 3: rcosc calibrate); falta saber que significan los selectores y la semantica del grupo; callers aun _maybe
VERIFY 0x3B1C | power_rcosc_calibrate_state_machine_maybe -> power_rcosc_calibrate_state_machine_lowconf | confianza baja | FSM 12 estados (byte en struct+0xE4) con AUX WUC, DDI bitfield r/w, Clock_start, libera Power dep 14/constraint 2; encaja con calibracion RCOSC de PowerCC26XX pero falta confirmar valor de dep 14 y si es LF o HF; callers aun _maybe/lowconf
VERIFY 0xDB58 | app_struct_init_default_maybe -> app_struct_init_default_lowconf | confianza baja | Init de struct {+0=0,+4=-1,+8(byte)=1}; usado por pin_init, construct de driver, timer start oneshot -> parece init generico de Params/handle (p.ej. lista/estado) pero falta identificar el tipo concreto
VERIFY 0xD8A4 | gfx_buffer_write_byte_maybe -> gfx_buffer_write_byte | confianza alta | Envuelve gfx_buffer_write_clamped(a1,a2,&byte,1); devuelve el byte escrito o -1 si no escribe 1; callers inflate_read_bits/gzip_decompress: escritura de byte de salida
VERIFY 0xD874 | hal_flash_erase_app_region_maybe -> hal_flash_erase_app_region_lowconf | confianza baja | Borra 14 sectores de 4KB 0xF000-0x1CFFF via callee aun _maybe; callers OTA/image header/factory reset/epd image slots sugieren region de datos/imagenes (no codigo app); falta confirmar rol de la region y del callee de borrado
VERIFY 0xD3D4 | util_nibble_lookup_maybe -> util_nibble_lookup | confianza media | Copia tabla de 16 bytes (0x998: 01 02 04 04 04 04 04 04 04 06 08 04 04 04 04 04) y devuelve tabla[a1&0xF]; mecanica segura, significado de los valores (posibles tiempos/espera de semaforo RX) sin confirmar
VERIFY 0xCFC0 | hal_ssi1_cmd_nibble_read_byte_maybe -> hal_ssi1_cmd_nibble_read_byte | confianza media | CS (DIO4) bajo, SSI1 xfer 0x20|(cmd&0xF), xfer 0xFF y devuelve byte leido, CS alto; patron lectura de registro SPI. Hex-Rays no decompila; verificado en desensamblado. Perifero destino sin identificar
VERIFY 0xCF4C | app_cfg_set_params_and_load_maybe -> app_cfg_set_params_and_load_lowconf | confianza baja | Guarda 5 params (3 bytes, 2 halfwords) en struct global y llama a app_cfg_load_with_crc_retry_maybe (aun _maybe); falta saber que config/perifero configura (callers EPD/estado/cmd 0xC0)
VERIFY 0xCB54 | app_clock_restart_scaled_period_maybe -> app_clock_restart_scaled_period | confianza media | Clock_stop, periodo=k*n (campo 0x10), setTimeout(k*n), salta a Clock_start; mecanica clara, callers (set clock period cmd/evento) aun _maybe
VERIFY 0xB630 | ti_sysbios_hal_Hwi_construct_maybe -> ti_sysbios_hal_Hwi_construct | confianza media | Hwi_construct hal: convierte Params hal->m3 y delega en construct_checked (aún _maybe)
VERIFY 0xABD4 | app_led_apply_mask_maybe -> app_led_apply_mask | confianza media | aplica máscara de LEDs vía led0_switch; significado de canal 0xE sin resolver
VERIFY 0x8CFA | crypto_aes_op4_single_block_maybe -> crypto_aes_op4_single_block_lowconf | confianza baja | falta semántica op 4 vs op 5 (encrypt/decrypt) y callees _maybe
VERIFY 0x7BEC | drv_pin_open_maybe -> drv_pin_open | confianza alta | PIN_open: semáforo, valida pines (0xFE/0xFF), configura cada pin
VERIFY 0xDE3C | util_thunk_struct_set_fields_maybe -> util_thunk_struct_set_fields_lowconf | confianza baja | thunk a util_set_fields_8_4; campos sin semántica
VERIFY 0xDCFC | app_global_dword_get_maybe -> app_global_dword_get_lowconf | confianza baja | getter de global 0x20002C34 (¿entry RX actual?); falta confirmar
VERIFY 0xD9F0 | app_list_advance_clear_flag_maybe -> rf_rx_entry_advance_set_pending | confianza media | layout rfc_dataEntry_t (next@0,status@4): status=PENDING y avanza a la siguiente entry
VERIFY 0xCDBC | app_sem_pend_then_release_constraint_maybe -> crypto_trans_sem_pend_release_constraint | confianza media | pend transSem del driver Crypto, libera constraint 2, post; ret 1 en timeout
VERIFY 0xCB80 | app_clock_stop_and_reset_state_maybe -> app_clock_stop_and_reset_state_lowconf | confianza baja | falta identidad del Clock y significado de 3 variables de estado
VERIFY 0xCAFC | app_cfg_load_with_crc_retry_maybe -> app_cfg_load_with_crc_retry | confianza media | carga 18 B de config con CRC, 3 reintentos
VERIFY 0xbdec | rf_run_cmd_3803_sync_maybe -> rf_prop_tx_adv_run_sync | confianza media | cmd 0x3803 = CMD_PROP_TX_ADV confirmado en RF_Op global; layout de campos +0x10/+0x18/+0x1C no verificado contra SDK
VERIFY 0xac74 | app_cfg_crc16_compute_maybe -> app_cfg_crc16_compute_lowconf | confianza baja | falta identificar el bloque global y el callee _maybe
VERIFY 0xa8a4 | util_huffman_decode_symbol_maybe -> util_huffman_decode_symbol | confianza media | árbol Huffman estilo inflate; caller inflate_read_code_lengths (firme) lo confirma
VERIFY 0x9b60 | hal_ssi1_ext_write_paged_maybe -> hal_ssi1_ext_write_paged | confianza media | comportamiento claro; chip/callee de bloque aún _maybe
VERIFY 0x8bfc | app_params_sanitize_maybe -> app_params_sanitize_lowconf | confianza baja | falta significado de struct de parámetros y del acumulador global
VERIFY 0x770c | app_busy_flags_clear_and_notify_maybe -> app_busy_flags_clear_and_notify_lowconf | confianza baja | probable interna del driver RF (callers rf_/fsm); falta layout del objeto y confirmar con RF.c
VERIFY 0x6688 | nv_flash_fill_range_rmw_maybe -> nv_flash_fill_range_rmw_lowconf | confianza baja | falta valor de relleno y semántica de cb; callers _maybe
VERIFY 0x6260 | util_huffman_build_tree_maybe -> util_huffman_build_tree | confianza media | algoritmo canónico inflate reconocible; par con util_huffman_decode_symbol
VERIFY 0x4f84 | rf_rx_scan_collect_7b_entries_maybe -> rf_rx_scan_collect_7b_entries_lowconf | confianza baja | comportamiento legible pero semántica de entradas y callees sin resolver
VERIFY 0xdce4 | app_global_u32_get_maybe -> Power_getConstraintMask | confianza alta | global = campo mask de Power_setConstraint/releaseConstraint (firmes)
VERIFY 0xAD52 | util_pop_fragment_AD52_maybe -> util_pop_fragment_AD52_lowconf | confianza baja | Fragmento POP{R1-R4,R7,PC} (epilogo compartido), no es funcion real; falta redelimitar funciones 0xAD14/0xAD38 y crear/borrar func
VERIFY 0x64 | sys_thunk_to_off_6C_maybe -> sys_thunk_to_off_6C_lowconf | confianza baja | Thunk via off_6C; falta resolver el destino de off_6C (puntero en RAM/ROM) y el rol de las refs en 0x20002c80/0x20003dfc/0x20003e00
VERIFY 0x1F2F4 | hal_rx_fifo_read_blocking_maybe -> hal_ssi_data_get_blocking | confianza alta | Espera SR bit2 (RNE) y lee DR (base+8): equivale a SSIDataGet bloqueante; callers SSI0 read/write drain
VERIFY 0x1EF24 | hal_ssi0_read_buf_maybe -> hal_ssi0_read_buf | confianza media | Lee len bytes por SSI0 enviando 0 dummy; callers ext_flash_read_data/wait_wip_clear; devuelve -1 si TX FIFO llena
VERIFY 0xDBB8 | util_struct_init_cursor_maybe -> util_struct_init_zero_idx_m1 | confianza media | p[0]=p[1]=p[3]=0, p[2]=-1; nombre mecanico, rol del struct sin determinar; callers drv_instance_construct y pin_init
VERIFY 0xDB38 | util_u16_field_0x14_nonzero_maybe -> util_u16_field_0x14_nonzero | confianza media | Devuelve util_get_u16_at_0x14(a1)!=0; semantica del campo +0x14 desconocida (nombre descriptivo)
VERIFY 0xDAB8 | app_time_get64_maybe -> timestamp_get64_delegate | confianza media | Llamada indirecta (+0x30 de tabla) que devuelve u64; caller xdc_runtime_Timestamp_get64__E y callee AONRTCCurrent64BitValueGet
VERIFY 0xDA82 | app_global_prev_word_set_maybe -> app_global_prev_word_set_lowconf | confianza baja | Escribe en *(off_DA8C-1); falta identificar el global off_DA8C y su rol (callers app_sched_disable_enter_lowconf son lowconf)
VERIFY 0xDA7C | app_global_word_set_maybe -> app_global_word_set_lowconf | confianza baja | Escribe en *off_DA8C; falta identificar el global y su rol (pareja de 0xDA82)
VERIFY 0xDA40 | app_state_reset_unless_11_maybe -> app_state_reset_unless_11_lowconf | confianza baja | Llama app_state_reset_lowconf si byte global!=11; falta significado del estado 11 y de la maquina de estados app_proto_state_machine_maybe
VERIFY 0xDA04 | app_default_cfg_copy_maybe -> rf_params_init_defaults | confianza media | coincide con RF_defaultParams del SDK; callers son RF open / driver construct
VERIFY 0xD630 | app_mailbox_drain_maybe -> app_mailbox_drain | confianza media | comportamiento inequivoco; 3 callers en la maquina de estados de protocolo (aun _maybe)
VERIFY 0xD354 | app_cfg_crc_valid_maybe -> app_blk26_crc_valid | confianza media | wrapper de _check_crcs; nombre neutro, semantica del bloque sin resolver
VERIFY 0xD170 | app_cfg_block21_load_with_crc_retry_maybe -> app_blk21_load_crc_retry | confianza media | mecanica clara via copy_mem_and_checkcrc; semantica del bloque sin resolver
VERIFY 0xCE84 | hal_flash_erase_sector_led_indicated_maybe -> hal_flash_erase_sector_led_indicated | confianza media | wrapper claro; borrado confirmado via callee que llama ROM EraseSector; 3 callers
VERIFY 0xCCA4 | hal_reg_wait_read_maybe -> hal_ssi1_wait_rne_read_dr | confianza alta | registros confirmados por simbolos SSI1_DR/SR; callers son rutinas SSI1 rx/xfer
VERIFY 0xC894 | hal_chip_id_class_get_maybe -> hal_chipinfo_icepick_class_get | confianza media | registro y wafer ID confirmados; semantica del enum de retorno sin verificar contra driverlib
VERIFY 0xC1C4 | app_list_copy_current_and_advance_maybe -> app_list_copy_current_and_advance_lowconf | confianza baja | propósito no claro; callees lowconf; buffer local descartado
VERIFY 0xBDB4 | app_list_tail_check_0x809_maybe -> app_list_tail_check_0x809_lowconf | confianza baja | contexto RF plausible pero IDs/layout sin verificar
VERIFY 0xBA20 | sys_swi_construct_with_params_maybe -> sys_swi_construct | confianza media | patron de Swi_construct de SYS/BIOS; callees ya nombrados; callers: drv_instance_construct, pin_init
VERIFY 0xB878 | hal_ssi1_ext_write_block_addr10_maybe -> hal_ssi1_ext_write_block_addr10 | confianza media | secuencia verificada en disasm; callees aun maybe/lowconf; chip externo sin identificar
VERIFY 0xA58C | app_nv_slots_release_unmasked_maybe -> app_nv_slots_release_unmasked | confianza media | logica verificada en decompilacion; callers de almacenamiento NV de imagen/RX; flush callee aun lowconf
VERIFY 0xA248 | nv_file_write_checked_maybe -> nv_file_write_checked_lowconf | confianza baja | mecanica clara pero dominio (NV file vs graphics buffer) contradictorio entre nombres de callees y callers
VERIFY 0x9C2C | app_reg_to_level_lookup_maybe -> hal_batmon_level_update | confianza alta | registro AON_BATMON_BAT y tabla verificados; callers RF/EPD/init usan el nivel
VERIFY 0x8C7C | crypto_aes_op5_single_block_maybe -> crypto_aes_op5_single_block_lowconf | confianza baja | operacion crypto exacta sin identificar; muchos callees aun maybe
VERIFY 0x6E2C | hal_ssi_master_init_maybe -> hal_ssi_master_init | confianza media | PRCM periph on, reloj SSI, config master+pines IOC, vacia RX FIFO; callees aun _maybe
VERIFY 0x4BDC | app_clocks_power_init_once_maybe -> app_clocks_power_init_once_lowconf | confianza baja | init perezosa de 3 Clocks + Power_setConstraint; faltan callbacks y subsistema
VERIFY 0x1F30C | hal_ssi_wait_tnf_put_data_maybe -> hal_ssi_wait_tnf_put_data | confianza alta | espera SR.TNF y escribe DR (SSIDataPut)
VERIFY 0x1F230 | hal_rx_fifo_try_read_maybe -> hal_ssi_data_get_non_blocking | confianza alta | SR.RNE + lectura DR (SSIDataGetNonBlocking)
VERIFY 0x1F1D4 | hal_vims_mode_enable_if_maybe -> hal_vims_mode_enable_if | confianza media | VIMSModeSet(1) condicional; par de flash_*_vims_safe
VERIFY 0x1EFC4 | epd_spi_send_const_byte6_maybe -> ext_flash_write_enable | confianza alta | cmd 0x06 (WREN) por SSI0 con CS; el pin se llama setpin_EPD_POWER_ON_* (nombre engañoso, es CS); callers ext_flash_write_data/erase_4k
VERIFY 0x1EEEC | hal_vims_disable_wait_save_mode_maybe -> hal_vims_disable_wait_save_mode | confianza media | desactiva VIMS, espera, devuelve modo previo
VERIFY 0x1EDE4 | hal_prcm_domain_power_on_wait_maybe -> hal_prcm_domain_power_off_wait | confianza media | usa RunDisable/PowerDomainOff y espera status==2: es apagado, el nombre anterior era erroneo
VERIFY 0x1ECB4 | ext_flash_probe_id_valid_maybe -> ext_flash_probe_id_valid | confianza media | cmd 0x90 read ID, valido si ningun byte es 0xFF
VERIFY 0xDE80 | osal_queue_get_slot_init_thunk_maybe -> osal_queue_get_slot_init_thunk_lowconf | confianza baja | thunk a sysbios_sched_obj_init_prio_mask_readyq_maybe; falta resolver callee y tipo de objeto
VERIFY 0xDD44 | app_rf_rx_queue_init_and_open_cfg_a_maybe -> app_rf_rx_queue_init_and_open_cfg_a_lowconf | confianza baja | wrapper de dos callees aun _maybe
VERIFY 0xDC64 | util_is_mode_0_or_3_maybe -> util_is_zero_or_three | confianza alta | predicado a==0||a==3 (nombre literal); semantica del valor sin resolver
VERIFY 0xDC08 | app_global_u8_times_200_maybe -> app_global_u8_times_200_lowconf | confianza baja | Devuelve 200*byte global (0x20002A87) como u16. Falta: significado del byte/unidad; callers aún _maybe
VERIFY 0xDB98 | app_global_16b_copy_set_maybe -> app_global_16b_copy_set_lowconf | confianza baja | memcpy de 16 bytes a global 0x21000018. Falta: rol del buffer (callers fsmSetupState/fsmChangePhyState sugieren estado de fase/PHY, sin confirmar)
VERIFY 0xDAE8 | hal_rx_fifo_try_read_dup_maybe -> hal_ssi_data_get_non_blocking_dup | confianza alta | Copia duplicada de hal_ssi_data_get_non_blocking (0x1F230): SR.RNE (+0xC bit2) -> lee DR (+8). Callers: hal_ssi_master_init
VERIFY 0xDA68 | app_rf_set_freq_channel_maybe -> app_rf_set_freq_channel_lowconf | confianza baja | Wrapper de rf_post_cmd_mode_setup_chan_lookup_lowconf(byte global 0x20004141,2401,0). Falta: callee aún lowconf, semántica de 2401
VERIFY 0xD7B4 | hal_field_16_3b_get_or_neg1_maybe -> hal_chipinfo_package_type_get | confianza media | Lee FCFG1_USER_ID (0x50001294) bits[18:16]; >=6 -> -1 (desconocido). Encaja con ChipInfo_GetPackageType (valores 0..4/unknown); offset de campo no verificado contra SDK. Callers: pin_init, hal_trim_value_7bit_adjust
VERIFY 0xD79C | hal_temperature_offset_get_maybe -> hal_temperature_offset_get | confianza media | Byte con signo de Temperature_Offsets: byte alto si a1!=0, si no el bajo. Caller get_temp (nombrado)
VERIFY 0xD5F8 | util_idx_match_or_wildcard_maybe -> util_idx_match_or_wildcard | confianza media | 1 si a1<8 y (a2==a1 o a2==0xFF comodin) con a2<8 o 0xFF; si no 0. Comportamiento inequívoco; propósito (índice de slot/imagen) no confirmado, callers aún _maybe
VERIFY 0xD3F4 | app_byte_matches_or_flag_maybe -> app_byte_matches_or_flag_lowconf | confianza baja | byte global==a1 || flag global!=0. Falta: identidad de ambos globales; callers (rx_pkt_state_transition) aún _maybe
VERIFY 0xD2EC | app_task_restore_with_hook_maybe -> app_task_restore_with_hook_lowconf | confianza baja | Si callback global != 0 lo llama con arg y luego Task_restore(key). Falta: identidad del hook y rol en la secuencia de standby (callers power_enter_standby_sequence aún _maybe)
VERIFY 0xD28C | hal_ssi1_tx_byte_wait_maybe -> hal_ssi1_tx_byte_wait | confianza media | Espera SR.TNF (bit1, mask 2) de SSI1 o abortar si flag global==1; escribe c en SSI1_DR. Si el flag aborta, no escribe. Callers: hal_ssi1_write_buf, hal_ssi1_xfer_byte_drain_rx
VERIFY 0xD200 | app_global_word_reset_if_set_maybe -> app_global_word_reset_if_set_lowconf | confianza baja | callees (prev_word_set/word_set) y callers (boot/exit) siguen en maybe/lowconf; falta identificar el global y su semantica
VERIFY 0xD1B8 | app_cfg_set_byte_save_restart_clock_maybe -> app_cfg_set_byte_save_restart_clock | confianza media | guarda byte de config +0xC si cambia, app_cfg_save_with_crc y reinicia reloj con ese periodo; callees firmes. Semantica exacta del byte sin determinar
VERIFY 0xCED4 | app_clock_restart_scaled_alt_maybe -> app_clock_restart_scaled_alt | confianza media | Clock_stop + Clock_setTimeout(k*n) y cae al tail con Clock_start (decompilador lo muestra como JUMPOUT); callees SYS/BIOS firmes. 'alt' = variante de app_clock_restart_scaled_period con otro reloj
VERIFY 0xCEAC | app_status_code_select_maybe -> app_status_code_select_lowconf | confianza baja | devuelve 28/7/3 segun bytes de struct global y pone un global a 0; faltan los callers (state machine/pkt validate, aun maybe) para saber si son codigos de estado/error
VERIFY 0xCCF4 | hal_irq_locked_wait_flag_call_maybe -> hal_irq_locked_wait_flag_call_lowconf | confianza baja | con IRQ off espera flag global, llama cb y marca flag=1; el spin con IRQ deshabilitadas es sospechoso y los callers siguen en maybe: falta saber que flag es
VERIFY 0xCCCC | util_dlist_enqueue_job_maybe -> util_dlist_enqueue_job_lowconf | confianza baja | rellena nodo (+8,+0xC,+0x10) y lo encola con util_dlist_put_tail_irq_safe en lista global; -3 si null. Falta confirmar que el nodo es un 'job' (callers aun maybe)
VERIFY 0xCC54 | app_radio_tx_load_start_wait_maybe -> app_radio_tx_load_start_wait_lowconf | confianza baja | carga buf en FIFO via SSI1 (cmd 0x80), reg4=0x55 y espera ctx[6]!=0 o reg7 bit3 (err=11). El prefijo 'radio' es dudoso: SSI1 sugiere chip externo, no la radio del SoC; callees lowconf
VERIFY 0xCC2C | hal_hwi_mask_bit_clear_maybe -> hal_hwi_mask_bit_clear_lowconf | confianza baja | con Hwi deshabilitado limpia el bit *a2 del byte +8 del objeto *a1 y pone *a2=-1. Callers (aes ops, lowconf) no aclaran el objeto; parece des-registro de una mascara de interrupciones/eventos
VERIFY 0xCAA4 | app_cfg_block18_load_with_crc_retry_maybe -> app_cfg_block18_load_with_crc_retry | confianza media | copy_mem_and_checkcrc(flash 0x1CEA0+88*4, 2688, dst, 0x12) con hasta 3 reintentos; true si resultado!=0. Callee firme; falta saber que bloque de config es
VERIFY 0xC99C | util_check_bytes_masked_word_maybe -> util_check_bytes_masked_word | confianza media | lee word en base+off, anula byte 2 y compara 4 bytes con word global via check_bytes; true si iguales. Mecanica clara; semantica del word global sin determinar
VERIFY 0xCB36 | app_cfg_block19_load_with_crc_retry_maybe -> app_blk19_load_crc_retry | confianza media | copy_mem_and_checkcrc(flash 0x1D000, 0x600, RAM 0x20002B70, 0x13) con hasta 3 reintentos; hermana de app_blk21_load_crc_retry. Inicio real de funcion 0xCB28 (IDA lo parte en 0xCB36)
VERIFY 0xC918 | app_slot_mask_set_if_match_maybe -> app_slot_mask_set_if_match_lowconf | confianza baja | estado en 0x200025F8 (usado por pin_init/drv_pin_open); falta identificar registro 0x600220E0 y tabla +37; callers (pin13) aun _maybe
VERIFY 0xC6BC | app_copy_entries_until_25_maybe -> app_copy_entries_until_25_lowconf | confianza baja | copia 68B de flash 0x1D500 a RAM 0x20003EB4 hasta (n+1)/2 veces o byte==25; falta semantica del registro/estructura y callers sin resolver
VERIFY 0xC53C | rf_run_schedule_cmd_set_params_maybe -> rf_run_schedule_cmd_set_params | confianza media | rellena op+0x10/+0x18/+0x1C del RF_Op global 0x20004394 y llama RF_runScheduleCmd(handle 0x20002708); nombre describe mecanica, campos exactos sin fijar
VERIFY 0xC4DC | hal_ssi1_write_buf_maybe -> hal_ssi1_write_buf | confianza media | envia n bytes por SSI1 descartando RX; aborta con 255 si flag 0x20004143==1 (semantica del flag pendiente)
VERIFY 0xC190 | app_err_code_select_maybe -> app_err_code_select_lowconf | confianza baja | escribe 151/152 en 0x2000410C si 0x20004014==0x11; falta semantica de ambos bytes; callers aun _maybe
VERIFY 0xC0F4 | hal_pin_setiocfg_dup_arg_maybe -> hal_pin_setiocfg_dup_arg_lowconf | confianza baja | stub que cae en 0xC0F6 (hal_pin_cfg_if_registered_maybe) con cfg 0x70000 (posible IRQ ambos flancos); falta resolver 0xC0F6 y el significado de cfg. NOTA: tabla 0x200025F8+37*4 = estado por pin del driver PIN (pin_init la rellena con 0/4; luego handle)
VERIFY 0xC0C0 | hal_pin_setiocfg_checked_maybe -> hal_pin_setiocfg_if_owner | confianza media | PINCC26XX_setIoCfg(cfg,pin) solo si estado[pin]==handle (tabla 0x200025F8+37*4 del PIN driver), ret 0 / 2
VERIFY 0xBF74 | app_leds_off_by_mask_maybe -> app_leds_restore_from_dout_mask | confianza media | restaura DIO1/14/0 a apagado si su bit en el snapshot de GPIO DOUT era 0; par de hal_flash_erase_sector_led_indicated; que sean LEDs inferido
VERIFY 0xBF04 | app_pin13_enable_set_maybe -> app_pin13_enable_set_lowconf | confianza baja | alterna cfg IRQ DIO13 (0x8000000D/0x8005000D) + limpia pendiente; no se sabe cual valor es enable ni para que sirve DIO13. Pista: 0xC0F4~PIN_setInterrupt (0x70000=PIN_BM_IRQ), 0xC0C0~PIN_setConfig, 0xC918~clrPendInterrupt con check de handle
VERIFY 0xBC88 | app_clock_stop_by_state_maybe -> app_clock_stop_by_state_lowconf | confianza baja | semantica de estados y clocks sin resolver; callers (app_event_flags_dispatch_maybe, app_state_countdown_step_maybe) aun _maybe
VERIFY 0xB778 | app_bitmap_clear_bit_checked_maybe -> app_bitmap_clear_bit_checked | confianza media | comportamiento mecanico inequivoco; nombre literal, semantica de id pendiente
VERIFY 0xB4F4 | hal_ssi_config_set_exp_clk_tail_maybe -> hal_ssi_config_set_exp_clk_tail_lowconf | confianza baja | funcion mal delimitada; necesita reparar limites antes de ascender
VERIFY 0xB0E4 | hal_ssi1_ext_rx_poll_read_pkt_maybe -> hal_ssi1_ext_rx_poll_read_pkt_lowconf | confianza baja | chip externo SSI1 y ctx sin identificar
VERIFY 0xB09C | osal_timer_set_next_tick_maybe -> osal_timer_set_next_tick_lowconf | confianza baja | analogia con Timer_setNextTick no confirmada; global y tabla indirecta sin resolver
VERIFY 0xB054 | app_gfx_write_entry_if_changed_maybe -> app_gfx_write_entry_if_changed_lowconf | confianza baja | prefijo gfx_ dudoso vs callers de NV; tabla de 10B sin identificar
VERIFY 0xB0 | boot_c_int00_maybe -> boot_trampoline_to_loc_b286_lowconf | confianza baja | nombre previo enganoso: es un stub/trampolin; reset vector real en 0xB280; destino 0xB286 por analizar
VERIFY 0xAFC4 | app_params_defaults_init_maybe -> app_params_defaults_init_lowconf | confianza baja | struct de 0x15 bytes sin identificar; significado de campos desconocido
VERIFY 0xAEDC | hal_rx_read_bytes_maybe -> hal_rx_read_bytes_lowconf | confianza baja | helper de espera util_set_field_8_if_flag2_maybe sin resolver; codigos de retorno sin confirmar
VERIFY 0xACA6 | app_copy_mem_checkcrc_retry3_stub_maybe -> app_copy_mem_checkcrc_retry3_stub_lowconf | confianza baja | funcion mal delimitada/solapada; callee aun _maybe
VERIFY 0xac24 | app_params_update_post_sem_maybe -> app_params_update_post_sem_lowconf | confianza baja | semaforos y struct de params sin identificar; callee tambien lowconf
VERIFY 0xa9a0 | app_state_tables_reset_maybe -> app_state_tables_reset_lowconf | confianza baja | semantica de tabla 0xFE y buffers 6B sin resolver; callers y callee sin nombre firme
VERIFY 0xa7fc | rf_client_release_refcount_maybe -> crypto_driver_close_refcount | confianza media | patron CryptoCC26XX_close (Hwi+2 Sem destruct+Power_releaseDependency+list remove); callers crypto_aes_*; nombre rf_ previo era erroneo
VERIFY 0x987c | app_osc_switch_restart_clock_by_flag_maybe -> app_osc_switch_restart_clock_by_flag_lowconf | confianza baja | callees y callers aun _maybe; no se confirma con PowerCC26XX
VERIFY 0x9738 | hal_hf_osc_rtc_calibrate_maybe -> hal_hf_osc_rtc_calibrate_lowconf | confianza baja | uso de HFSourceSafeSwitch+AON_RTC claro, pero semantica de la estimacion y valor de retorno sin confirmar
VERIFY 0x9658 | app_rf_open_radio_cfg_a_maybe -> app_rf_open_radio_cfg_a | confianza media | apertura RF clara y caller app_rf_reopen_by_mode firme; falta saber que modo/PHY es cfg_a
VERIFY 0x9060 | crypto_session_alloc_slot_maybe -> crypto_key_allocate | confianza media | patron CryptoCC26XX_allocateKey (bitmap 8 slots, CRYPTO_KEY_ANY=9, Configure_CRYPTO); callers aun lowconf
VERIFY 0x8df4 | rf_cmd_setup_and_post_maybe -> rf_cmd_setup_and_post | confianza media | rellena RF_Op global + startTime relativo + RF_postCmd; callers rx firmes; tipo exacto de comando sin fijar
VERIFY 0x8644 | rf_tx_pkt_with_crc16_maybe -> rf_tx_pkt_with_crc16_lowconf | confianza baja | CRC16 y canal claros, pero callees (schedule/mode) sin resolver; no se confirma TX ni formato; caller aun _maybe
VERIFY 0x6bf8 | app_rf_send_pkt_repeat_maybe -> app_rf_send_pkt_repeat | confianza media | construccion de paquete 26B + CRC16 + envio repetido con rf_run_schedule_cmd_set_params (firme); semantica del formato sin resolver
VERIFY 0x6338 | hal_periph_open_refcount_maybe -> hal_periph_open_refcount_lowconf | confianza baja | callers crypto_aes_*_lowconf; falta identificar driver (tabla off_6400)
VERIFY 0x52D8 | epd_image_slot_table_init_maybe -> epd_image_slot_table_init | confianza media | tabla de slots EPD/NV config; callers aun _maybe
VERIFY 0x4558 | rf_cmd_done_dispatch_next_maybe -> rf_cmd_done_callback_pop | confianza media | patron RF.c fin de cmd; renombrado por no despachar siguiente
VERIFY 0x3FC8 | rf_tx_cfg_pkt_26b_repeat_maybe -> rf_tx_cfg_pkt_26b_repeat_lowconf | confianza baja | falta significado del paquete 26B/protocolo
VERIFY 0x3784 | util_udiv64_shift_subtract_maybe -> __aeabi_uldivmod | confianza alta | RTS uldivmod desenrollado
VERIFY 0x3584 | drv_instance_construct_sem_clocks_maybe -> rf_open_instance | confianza media | equivale a RF_open; no contrastado con RF.c
VERIFY 0x22A4 | gzip_decompress_to_gfx_buffer_maybe -> gzip_decompress_to_gfx_buffer | confianza alta | gzip/inflate completo, magic 0x8B1F
VERIFY 0x1F294 | boot_main_oad_then_power_down_maybe -> boot_main_oad_then_power_down_lowconf | confianza baja | callees aun _maybe
VERIFY 0x1F208 | sys_halt_irq_disabled_maybe -> sys_halt_irq_disabled | confianza media | halt con IRQ off; contexto assert/exit sin confirmar
VERIFY 0x1F1F0 | crt_call_main_with_args_maybe -> crt_call_main_with_args_lowconf | confianza baja | parece _args_main; callee no confirmado como main
VERIFY 0x1F19C | flash_sector_erase_rom_wrapper_maybe -> flash_sector_erase_rom_wrapper | confianza alta | Wrapper de FlashSectorErase (ROM, tabla +0x14); unico caller flash_erase_range_vims_safe; limpia bit-band tras erase
VERIFY 0x1F180 | flash_program_rom_wrapper_maybe -> flash_program_rom_wrapper | confianza alta | Wrapper de FlashProgram (ROM, tabla +0x18) con (buf,addr,len); unico caller flash_program_vims_safe
VERIFY 0x1F160 | app_flash_marker_byte_is_0x40_maybe -> app_flash_marker_byte_is_0x40_lowconf | confianza baja | Lee 1 byte en 0x1da40 y compara con 0x40; falta saber que representa ese byte (cabecera OAD/boot) -- revisar en boot_oad_main
VERIFY 0x1F07C | app_flash_signature_check_maybe -> app_flash_signature_check_lowconf | confianza baja | Copia 19 bytes de flash (dword_1D544+47) a RAM y compara dword con constante; falta saber que firma/cabecera es y el valor esperado
VERIFY 0x1EF5C | hal_read_dio2_temp_iocfg_maybe -> hal_read_dio2_temp_iocfg | confianza media | Lee nivel de DIO2 reconfigurando IOCFG2 temporalmente como input y restaurando; falta saber para que usa boot_oad_main el pin (p.ej. boton de bootloader)
VERIFY 0x1EC1C | crt_exit_run_handlers_maybe -> crt_exit_run_handlers | confianza media | Patron exit() de TI RTS: ejecuta hooks de finalizacion y cae en sys_halt_loop; unico caller crt_c_int00_boot
VERIFY 0x1EC14 | sys_halt_loop_maybe -> sys_halt_loop | confianza media | Llama util_nop_stub y entra en bucle infinito (noreturn); unico caller crt_exit_run_handlers
VERIFY 0x1EBBC | hal_prcm_periph_run_disable_power_off_maybe -> hal_prcm_periph_run_disable_power_off | confianza media | Via tabla ROM PRCM: PRCMPeripheralRunDisable(0x100, 0x500) esperando flag y PRCMPowerDomainOff(6) hasta status==2 (OFF); el nombre describe las acciones, no que periferico es (caller ext_flash_power_down_wait_maybe sigue pendiente)
VERIFY 0x1EB64 | hal_vims_prcm_power_down_seq_maybe -> hal_vims_prcm_power_down_seq_lowconf | confianza baja | Secuencia PRCMPowerDomainOff(0x20), VIMSModeSet(modo 3), PRCMDeepSleep; falta confirmar modo VIMS 3 y proposito exacto; caller boot_main_oad_then_power_down_lowconf tambien sin resolver
VERIFY 0x1EA40 | app_select_ops_by_flag_and_call_maybe -> app_select_ops_by_flag_and_call_lowconf | confianza baja | Lee 4 bytes de flash, extrae bit24 para elegir tabla de ops y llama (*ops)[5]; falta identificar las tablas de ops y el significado del flag
VERIFY 0x1F1B8 | hal_gpio_pin_cfg_and_set_high_maybe -> hal_gpio_pin_cfg_nopull_output_enable | confianza media | set_IOCFG_index(pin,0,0x6000) + escritura 1 en alias bit-band 0x42441a00 = GPIO DOE31_0 (0x400220D0): habilita salida (no DOUT como decia el comentario previo); caller 0x1EB14 fuera de funcion, no resuelto
VERIFY 0x1EFF4 | ext_flash_power_down_wait_maybe -> ext_flash_power_down_wait | confianza media | Envia 0xB9 por SSI0, sondea ID hasta 10 veces y apaga periferico; los setpin_EPD_POWER_ON_* usados como CS pueden estar mal nombrados
VERIFY 0x1EF5A | sys_hang_forever_maybe -> sys_hang_forever | confianza alta | Bucle infinito `b .`, sin callers externos
VERIFY 0x1E8F4 | app_image_crc16_calc_maybe -> app_image_crc16_calc | confianza media | Lee imagen en bloques de 4096 via callback de tabla de ops y acumula crc16_ccitt
VERIFY 0x1E778 | sys_trim_setup_rom_sequence_maybe -> sys_trim_device_setup | confianza media | SetupAfterColdResetWakeupFromShutDownCfg1/2/3 via SETUP_ROMTable + AUXWUCPowerCtrl(2); equivale a SetupTrimDevice de driverlib
VERIFY 0x1E6E4 | hal_ssi_pins_cfg_maybe -> hal_ssi_pins_cfg | confianza alta | Asigna 4 pines a IOC ids SSI0 (9..12) o SSI1 (33..36) segun base; caller hal_ssi0_init_master_enable
VERIFY 0x1E0C8 | oad_image_copy_verify_flash_maybe -> oad_image_copy_verify_flash | confianza media | Copia por bloques de 4096 con flash_program_vims_safe, relee y compara (7), CRC16 (3), fallo inicio (8), ok 0
VERIFY 0x1E5A4 | oad_image_validate_and_copy_maybe -> oad_image_validate_and_copy | confianza media | CRC16 origen vs cabecera, hasta 5 intentos de copy_verify, check_string_crc final; retorna 0/2/5/9
VERIFY 0x1E4F8 | sys_boot_device_init_maybe -> sys_boot_device_init | confianza media | Check_DEVICE_ID + sys_trim_device_setup + cache mode + config regs; registros exactos sin identificar; caller crt_c_int00_boot_maybe pendiente
VERIFY 0x1E390 | boot_oad_main_maybe -> boot_oad_main_lowconf | confianza baja | Logica de arranque/OAD; falta significado de firma/marcador 0x40, DIO2, codigos de nullsub_3 y callees lowconf (signature_check, select_ops_by_flag, marker_byte_is_0x40)
VERIFY 0xBC | sys_call_off_C4_thunk_maybe -> sys_call_off_C4_thunk_lowconf | confianza baja | Thunk BLX a off_C4 (0x9D5); destino 0x9D4 no decodifica como codigo coherente, falta resolver destino real
VERIFY 0x1C8 | boot_get_global_ptr_maybe -> boot_get_global_ptr_lowconf | confianza baja | Rama de un switch por id (devuelve 0x210004F9), no funcion independiente; falta reconstruir funcion padre ~0x1A0 y rol de la estructura RAM
VERIFY 0x1D8 | boot_pre_init_dispatch_maybe -> boot_pre_init_dispatch_lowconf | confianza baja | Lee flags de config RAM 0x21000144 y salta a trampolin loc_B286; sin evidencia de proposito; falta estructura RAM y destino del trampolin; prefijo boot_ dudoso
VERIFY 0x1330 | app_proto_state_machine_maybe -> app_proto_state_machine | confianza media | Switch sobre a1[3] (~30 estados) con RX/TX RF, CRC, AES16, mailbox y relojes; nombre generico, semantica por estado pendiente (callees aun maybe/lowconf)
VERIFY 0x18C4 | app_rx_ctx_state_poll_loop_maybe -> app_rx_ctx_state_poll_loop_lowconf | confianza baja | SSI init + bucle de estados de ctx con relojes, termina en SetUp_NFC_PINS; falta significado de estados y rol SSI/NFC; 'rx' hipotetico
VERIFY 0x2980 | app_rx_pkt_cmd_dispatch_aes_auth_maybe -> app_rx_pkt_cmd_dispatch_aes_auth_lowconf | confianza baja | Dispatch por comando con handshake AES challenge-response y lecturas SSI1; protocolo no identificado, callees crypto_aes_op4/op5 y ssi1_cmd_read_bytes aun lowconf
VERIFY 0x313C | power_enter_standby_sequence_maybe -> power_sleep | confianza alta | Coincide con Power_sleep (PowerCC26XX.c): ret -2/-5/-1, estados 1->2->3->1, power_notify_clients 1/4/8, Swi_disable, hooks de power; callees aun lowconf
VERIFY 0x3378 | rf_tx_power_setup_from_rssi_maybe -> SysCtrlSetRechargeBeforePowerDown | confianza alta | Es driverlib sys_ctrl: temperatura (BatMon) -> recharge VDDR con tabla y cache; caller power_sleep; el nombre anterior (RF/RSSI) era erroneo
VERIFY 0x4404 | epd_rf_send_screen_cfg_pkt_repeat_maybe -> epd_rf_send_screen_cfg_pkt_repeat | confianza media | Paquete 26B con campos de EPD_Screen_config + CRC16, TX repetido por rf_prop_tx_adv_run_sync; semantica exacta de campos pendiente
VERIFY 0x47FC | epd_image_load_xor_verify_crc_maybe -> epd_image_load_xor_verify_crc | confianza media | Trozos 2048B, XOR opcional con previo, CRC16-CCITT vs hdr+11; modos de hdr+7 sin significado confirmado
VERIFY 0x4948 | app_ota_image_verify_or_halt_maybe -> app_ota_image_verify_or_halt_lowconf | confianza baja | CRC16+MD5 sobre cabecera 0xF000; rama de halt dudosa, callees/caller pendientes
VERIFY 0x4d18 | app_init_sequence_maybe -> app_init_sequence_lowconf | confianza baja | solo llama a 2 callees _maybe + hw init; propósito no confirmado
VERIFY 0x4e50 | epd_refresh_display_sequence_maybe -> epd_refresh_display_sequence | confianza media | listas de comandos EPD + carga de 2 buffers; caller epd_show_selected_image
VERIFY 0x54f8 | nv_image_slot_write_chunk_maybe -> nv_image_slot_write_chunk | confianza media | asigna slot NV y escribe chunk en offset+6; Event 32 sin slot
VERIFY 0x5710 | app_nv_image_table_rebuild_maybe -> app_nv_image_table_rebuild | confianza media | reconstruye tabla de imágenes desde cabeceras NV de 10B
VERIFY 0x5818 | app_image_header_handle_pkt_maybe -> app_image_header_handle_pkt_lowconf | confianza baja | falta formato de paquete/protocolo; caller y callees lowconf
VERIFY 0x5918 | epd_image_chunk_load_xor_crc_maybe -> epd_image_chunk_load_xor_crc | confianza media | lectura NV por trozos de 2048, XOR condicional y CRC16 acumulado
VERIFY 0x5c00 | app_blocks_nonzero_mask_build_maybe -> app_blocks_nonzero_mask_build_lowconf | confianza baja | decompilación confusa, semántica del bit sin confirmar
VERIFY 0x5cf0 | app_cfg_dedup_entries_save_maybe -> app_cfg_dedup_entries_save_lowconf | confianza baja | entradas de 7B sin identificar
VERIFY 0x5fbc | nv_image_slot_store_new_maybe -> nv_image_slot_store_new | confianza media | asigna slot y escribe cabecera+imagen EPD completa
VERIFY 0xDEB0 | util_get_field_0x10_maybe -> util_get_field_0x10_lowconf | confianza baja | getter de Mailbox+0x10 usado por pCb; falta layout del struct
VERIFY 0xDDFC | sys_thunk_to_cbd8_maybe -> sys_clock_get_timeout_thunk | confianza alta | thunk puro a ti_sysbios_knl_Clock_getTimeout__E
VERIFY 0xDD68 | boot_trim_setup_canary_check_maybe -> boot_trim_setup_canary_check_lowconf | confianza baja | callees aún _maybe; falta resolverlos
VERIFY 0xDD5C | util_load_literal_off8_maybe -> swi_read_cur_trigger | confianza media | único caller Swi_getTrigger; offset +8 del estado Swi no verificado
VERIFY 0xDCCC | util_fixed_point_sq_sub_maybe -> util_fixed_point_sq_sub_lowconf | confianza baja | caller aún _maybe; falta semántica de la calibración RCOSC
VERIFY 0xDC80 | app_time_get64_shr16_maybe -> sys_timestamp_get32_shr16 | confianza media | único caller xdc_runtime_Timestamp_get32__E
VERIFY 0xDC56 | hal_assert_chip_class_3_maybe -> hal_halt_if_chip_class_not_3 | confianza alta | comportamiento inequívoco; callee ancla hal_chipinfo_icepick_class_get
VERIFY 0xDC48 | util_set_field_8_if_flag2_maybe -> util_set_field_8_if_flag2_lowconf | confianza baja | caller también lowconf; falta identificar struct y flag
VERIFY 0xDC28 | hal_nvic_trigger_irq_maybe -> hal_nvic_trigger_irq | confianza alta | escribe STIR; único caller Hwi_post
VERIFY 0xDB78 | hal_reg_wait_bit0_clear_read_next_maybe -> hal_reg_wait_bit0_clear_read_next_lowconf | confianza baja | reg 0x400C9014/18 sin identificar; caller aún _maybe
VERIFY 0xDB68 | hal_reg_write_1_then_0_maybe -> hal_reg_write_1_then_0_lowconf | confianza baja | Pulso 1 y luego 0 vía alias bit-band 0x43920204 (=0x400C9010 bit1, dominio AUX). Falta: identificar el registro/bit y su papel en el muestreo ADC.
VERIFY 0xDB1E | sys_startup_start_mods_maybe -> sys_startup_start_mods | confianza media | Llama xdc_runtime_Startup_startMods__I(&tmp, 9); único caller xdc_runtime_Startup_exec__E.
VERIFY 0xDB0C | util_set_byte_16_or_18_by_hdr_maybe -> util_set_byte_16_or_18_by_hdr_lowconf | confianza baja | Escribe 16 si (hdr&0xE0)==0x20, si no 18, en a1[0] (parece estado siguiente de app_proto_state_machine, caso 20). Falta: significado de los estados 16/18.
VERIFY 0xDACC | sys_clock_tick_log_and_dispatch_maybe -> sys_clock_tick_log_and_swi_post | confianza media | Clock_logTick + salto a Swi_or/Swi_post (stub 0xD93C) con handle global; caller sys_clock_tick_flag_dispatch_maybe (rutina de tick). Aprox. Clock_tick de SYS/BIOS.
VERIFY 0xDA2C | app_counter_wrap_above_150_maybe -> app_counter_wrap_above_150_lowconf | confianza baja | Si byte global 0x2000410C > 150 lo pone a 0. Ese global lo usan ~60 funciones app (código de error/estado). Falta: semántica del global.
VERIFY 0xDA18 | sys_halt_irq_disabled_b_maybe -> sys_system_reset_irq_disabled | confianza media | Desactiva IRQs, escribe 1 en alias bit-band 0x432000FC (=0x40090007 bit7 => AON_SYSCTL RESETCTL.SYSRESET) y espera: reset del sistema. Gemela de sys_halt_irq_disabled.
VERIFY 0xD9DC | hal_reg_get_bit_off40_maybe -> hal_gpio_read_dio_bit | confianza alta | Lee bit n de GPIO base 0x40022080+0x40 = 0x400220C0 = GPIO DIN31_0 (GPIO_readDio).
VERIFY 0xD9C8 | util_scale_q4_by_ratio_4095_maybe -> hal_adc_raw_scale_by_ref | confianza media | 16*((raw*(ref>>4)+2047)/4095): escala lectura ADC 12 bit contra referencia (seleccionada por cfg). Único caller get_temp.
VERIFY 0xD99E | sys_bios_exit_maybe -> sys_bios_exit_func | confianza media | Resetea palabra global, setThreadType(Main), System_exit; caller ti_sysbios_BIOS_exit__E (BIOS exitFunc).
VERIFY 0xD944 | sys_stack_canary_check_maybe -> sys_rom_revision_check | confianza alta | Compara CC26xx_r2_REVISION__C (ROM, 0x10019B00) con 0x796E7242; si difiere trap infinito. No es stack canary.
VERIFY 0xD8BC | crt_call_main_noreturn_alt_maybe -> crt_call_main_noreturn_alt_lowconf | confianza baja | caller boot trampoline aún lowconf; no se sabe si es la variante activa
VERIFY 0xD76C | board_init_clocks_pins_halt_on_fail_maybe -> board_init_general_halt_on_fail | confianza media | patrón Board_initGeneral: clocks + PIN_init, halt si falla
VERIFY 0xD6D8 | hal_pin_open_global_a_or_halt_maybe -> hal_pin_open_global_a_or_halt | confianza media | PIN_open sobre bloque global RAM 0x200042E0, halt si NULL
VERIFY 0xD6A0 | hal_pin_open_global_b_or_halt_maybe -> hal_pin_open_global_b_or_halt | confianza media | igual que A con otro bloque global
VERIFY 0xD684 | util_set_flag_copy_u16_ret3_maybe -> util_set_flag_copy_u16_ret3_lowconf | confianza baja | semántica de globales y del retorno 3 desconocida
VERIFY 0xD668 | util_match_or_flag_if_less_maybe -> util_match_or_flag_if_less_lowconf | confianza baja | semántica del flag y de a1/a2 desconocida
VERIFY 0xD550 | hal_flash_erase_sector_clear_flag_maybe -> hal_flash_erase_sector_clear_hw_bit | confianza media | EraseSector ROM + limpia bit-band 0x42600484 (hardware FLASH, no flag RAM)
VERIFY 0xD4F4 | app_lookup_timeout_by_mode_maybe -> app_lookup_timeout_by_mode_lowconf | confianza baja | 750/1000 según a2; unidades y parámetros desconocidos
VERIFY 0xD4D6 | hal_pin_release_all_in_mask_maybe -> drv_pin_close | confianza media | PIN_close: libera todos los pines de la máscara; callee a4dc aún _maybe, caller semaphore_discount_counter sospechoso
VERIFY 0xD4B8 | hal_ssi1_send_ce_55_after_dio4_pulse_maybe -> hal_ssi1_send_ce_55_after_dio4_pulse_lowconf | confianza baja | DIO4 + bytes CE,55 por SSI1; dispositivo externo desconocido
VERIFY 0xD47C | hal_ssi1_cmd_a0_read_bytes_maybe -> hal_ssi1_cmd_a0_read_bytes_lowconf | confianza baja | DIO4 bajo (CS?), envia 0xA0 por SSI1, lee len bytes, DIO4 alto. Falta: identificar el periferico SPI externo y que son 0xA0 y los callees lowconf (xfer/rx_read)
VERIFY 0xD45C | sys_hook_set_field12_or_halt_maybe -> xdc_runtime_Error_raiseX_store_id_or_halt | confianza media | Llamada solo desde xdc_runtime_Error_raiseX__E: si eb==NULL o flag byte_1300==0 entra en bucle infinito (halt); si eb != Error_IgnoreBlock (0x200043F4) guarda un valor de pila en eb+0xC. Encaja con el patron Error_raiseX de XDC; nombre exacto del campo no confirmado
VERIFY 0xD394 | app_map_state_by_byte7_maybe -> app_map_state_by_byte7_lowconf | confianza baja | Lee byte en 0x20002A81; si ==7 llama app_map_id_to_state_lowconf(7) y devuelve 8, si no id 3 y devuelve 4. Falta: semantica del byte 0x20002A81 y de los estados (callee lowconf)
VERIFY 0xD224 | sys_hook_udiv_by_obj_u64_sat_maybe -> sys_hook_udiv_by_obj_u64_sat_lowconf | confianza baja | Calcula (0x7E90<<32) / u64 en obj+0x28 con __aeabi_uldivmod, saturando a 0xFFFFFFFF. Unico caller xdc_runtime_System_SupportProxy_putch__E (nombre del caller dudoso). Falta: significado de la constante 0x7E90 (conversion de frecuencia/timestamp?) y del objeto
VERIFY 0xD1DC | app_globals_set_if_flag_maybe -> app_globals_set_if_flag_lowconf | confianza baja | Llamada desde ti_sysbios_BIOS_startFunc__I: si word en 0x200001B4 !=0 guarda dos punteros de funcion (rtsgate enter / refcount_dec) en globales via helpers lowconf. Probable instalacion de hooks de lock de runtime (BIOS_rtsLock) pero sin confirmar; falta resolver los helpers set y los 2 punteros (ambos _maybe)
VERIFY 0xD104 | rf_rx_queue_init_or_halt_maybe -> rf_rx_queue_init_or_halt | confianza media | Llama rf_queue_define_queue(queue, buf=off_20002708+4, buf_len=0x2C, num_entries=1, length=0x20); si devuelve !=0 entra en bucle infinito (halt). 'rx' deducido del caller app_rf_rx_queue_init_and_open_cfg_a_lowconf, no confirmado
VERIFY 0xD0E0 | app_clock_create_100ticks_maybe -> app_clock_create_100ticks_lowconf | confianza baja | Clock_create(fxn=app_mailbox_post_cmd1_sub2_maybe, timeout=100 ticks, params en 0x200028D8, one-shot) y guarda handle en global. Falta: proposito del reloj (callback aun _maybe) y caller en 0x4d2c sin funcion definida
VERIFY 0xD0BC | app_clock_create_5000ticks_maybe -> app_clock_create_5000ticks_lowconf | confianza baja | Clock_create(fxn=app_rx_state_retry_event_post_maybe, timeout=5000 ticks) y guarda handle en 0x20004144. Falta: proposito (timeout de reintento RX?) pendiente de resolver callback y caller app_pin_clock_state_init_maybe
VERIFY 0xD098 | app_ringbuf_has_pending_maybe -> app_ringbuf_has_pending_lowconf | confianza baja | Compara bytes en 0x20002B86 y 0x20002B87 (indices?): si difieren devuelve 1; si iguales devuelve (tabla[idx] & byte_20002B94)!=0. Parece cola circular con mascara de bits, pero sin confirmar. Falta: semantica de las globales 0x20002B83.. y la tabla en 0xA94; caller aun _maybe
VERIFY 0xD050 | hal_trim_value_7bit_adjust_maybe -> hal_pin_get_num_dio | confianza media | Lee FCFG1_IOCONF.GPIO_CNT (bits 6:0 = nº de GPIOs del paquete), suma 1 si ChipInfo icepick class==1 y package type==2 (ajuste de variante); unico caller pin_init. Registro FCFG1 confirmado; condicion del +1 (variante de chip/paquete) no verificada contra driverlib
VERIFY 0xd008 | hal_osc_switch_then_store_rtc_maybe -> hal_osc_switch_then_store_rtc_lowconf | confianza baja | OSCClockSourceSet(3,1) (HF|MF -> XOSC_HF) y guarda AONRTCCurrentCompareValueGet en dword_20002B50. Falta: confirmar contra PowerCC26XX_switchXOSC_HF / calibracion y el uso de la global; unico caller (0x9890) es lowconf.
VERIFY 0xcf74 | app_init_state_tables_and_pins_maybe -> app_init_state_tables_and_pins_lowconf | confianza baja | Secuencia de init: copy entries, epd_image_slot_table_init, cfg reload, nv reset, pin open, pin/clock init, batmon, cfg key16. Falta: 5 de 8 callees siguen _maybe/_lowconf y el unico caller (0x4d28) no pertenece a ninguna funcion definida; no se puede confirmar si es app_init real.
VERIFY 0xcf24 | app_clock_a_restart_timeout_ms_maybe -> app_clock_a_restart_with_scaled_timeout | confianza media | Clock_stop(h) ; Clock_setTimeout(h, arg*100000) ; Clock_start(h) sobre el handle Clock en tabla RAM 0x200028C8+... (verificado en desasm, el decompilador pierde el start por JUMPOUT). Factor 100000 por unidad del argumento: no se asume que sea ms (el nombre _ms era suposicion).
VERIFY 0xcefc | app_clock_b_restart_timeout_ms_maybe -> app_clock_b_restart_with_scaled_timeout | confianza media | Gemelo de clock A: Clock_stop(h) ; Clock_setTimeout(h, arg*100000) ; Clock_start(h) con handle en 0x200028D4 (verificado en desasm). Unico caller app_proto_state_machine. No se asume que la unidad sea ms.
VERIFY 0xce34 | hal_pin_open_and_set_output_or_halt_maybe -> hal_pin_open_and_set_output_or_halt | confianza media | drv_pin_open(cfg,...) guarda handle en global; si NULL -> while(1); luego util_out_u32_set_checked(handle, val) y si !=0 -> while(1). Comportamiento verificado en decompilado; callees ya nombrados. Falta solo identificar el pin concreto (rol de hardware).
VERIFY 0xce0c | app_cmd_dispatch_by_id_maybe -> app_cmd_dispatch_by_id | confianza media | switch(id) 90/150/165/180 -> tail-call a 4 handlers (todos aun _maybe). El nombre es solo estructural (dispatcher), no afirma semantica de los comandos; el caller app_rx_pkt_cmd_handle_maybe sigue pendiente, por lo que 'cmd' es inferido.
VERIFY 0xcd94 | app_clock_create_oneshot_maybe -> app_clock_create_and_store_handle | confianza media | Clock_create(cb=app_evt128_post_and_flags_maybe, timeout=100000, params=0x200028FC, NULL) ; handle -> 0x200028CC; limpia 0x2000290C/0x20002910. 'oneshot' del nombre anterior NO verificado (params en RAM, rellenados en runtime) -> se elimina. Callback aun _maybe; caller 0x4d38 sin funcion definida.
VERIFY 0xcd6c | app_timeout_check_reset_state_maybe -> app_timeout_check_reset_state_lowconf | confianza baja | util_match_or_flag_if_less_lowconf(u16 a, u16 b); si !=0 -> app_state_reset_lowconf + memfill(state,0,6), ret 1. Falta: ambos callees son lowconf, asi que no se sabe que compara (¿timeout?) ni que estado resetea; 'timeout' en el nombre es suposicion.
VERIFY 0xcd44 | app_state_init_from_default_copy_maybe -> app_state_init_from_default_copy_lowconf | confianza baja | memcpy(0x21000448, 0x3C, 0x68); byte 0x210003BB=0; byte 0x21000374=1; ret 1. Mismo destino que rf_ram_cfg_copy_init_maybe (0xc5ce). Falta: identificar que es el bloque de 0x68 bytes en flash 0x3C (¿RF/radio cfg?) y el significado de los flags; unico caller es un thunk j_*.
VERIFY 0xcd1c | ti_sysbios_knl_Clock_scaleMsToTicks_maybe -> hal_timer_ms_to_ticks_cpufreq_div32 | confianza alta | BIOS_getCpuFreq(&f); k=(f.lo>>5)/1000 (ticks/ms a CPUfreq/32); si 0xFFFFFFFF/k < ms -> 0 (saturacion) sino k*ms. Verificado en desasm 0xcd1c-0xcd42. Unico caller es el timer start (ti_sysbios_family_timer_start_oneshot_maybe, 0x77a8). No es la Clock_scaleMsToTicks del SDK; se quita ese prefijo.
VERIFY 0xCC7C | hal_nfc_ssi_init_write_cfg_maybe -> hal_nfc_ssi_init_write_cfg | confianza media | SSI master init + escritura 0xC0 en reg ext 0x3B5 + SetUp_NFC_PINS; callees todos nombrados. Falta semantica del reg 0x3B5; unico caller app_pin_clock_state_init_maybe aun pendiente.
VERIFY 0xCC02 | app_cmd_sleep_ms_ret30_maybe -> app_cmd_task_sleep_ret30 | confianza media | Task_sleep(1000*campo 13 bits) si cabecera&0xE0==0x40, ret 30. Se quita '_ms' (unidad no verificada). Falta significado del 30 y del tipo de comando 0x40.
VERIFY 0xCB28 | app_cfg_load_1D000_retry3_maybe -> app_mem_load_1D000_crc_retry3 | confianza media | 3 reintentos copy_mem_and_checkcrc(0x1D000,0x600,&word_20002B70,0x13), ret bool. Se quita 'cfg' (no verificado). IDB: funcion truncada en 0xcb2c, solapa con app_blk19_load_crc_retry (0xcb2c). Falta: que contiene el bloque 0x1D000.
VERIFY 0xCB28 | app_mem_load_1D000_crc_retry3 -> app_flash_1D000_write_off600_crc_retry3 | confianza media | CORRECCION de entrada previa (0xCB28 'load' era erroneo): es ESCRITURA de 0x13 bytes de RAM 0x20002B70 a flash pagina 0x1D000 offset 0x600 (firma copy_mem_and_checkcrc(src=pagina,offset,dst=datos,size)). Falta contenido persistido.
VERIFY 0xCAD0 | app_copy_mem_checkcrc_retry3_maybe -> app_flash_1D000_write_off_A00_crc_retry3 | confianza media | Escritura RMW en pagina flash 0x1D000 offset 0xA00 (datos y len por parametro), 3 reintentos. Los nombres 'copy_mem' se reemplazan por semantica verificada en copy_mem_and_checkcrc. Falta contenido del campo.
VERIFY 0xCA78 | app_copy_mem_checkcrc_retry3_3072_maybe -> app_flash_1D000_write_off_C00_crc_retry3 | confianza media | Escritura RMW en pagina flash 0x1D000 offset 0xC00, 3 reintentos. Falta contenido del campo (el caller es lowconf).
VERIFY 0xC9F4 | app_clock_create_b_init_maybe -> app_clock_create_b_init_lowconf | confianza baja | Clock_create con cb app_global_flag_set_ret1_maybe, timeout 100000. Falta correspondencia A/B con los restart (handle +0xC vs 0x200028D4 ambiguo), callback _maybe y caller sin funcion (0x4d30).
VERIFY 0xC9C8 | app_clock_create_a_init_maybe -> app_clock_create_a_init_lowconf | confianza baja | Clock_create con cb app_global_flag_clear_ret0_maybe, timeout 100000, handle en obj+0xC. Falta correspondencia A/B, callback _maybe y caller sin funcion (0x4d34).
VERIFY 0xC970 | app_cfg_apply_state_params_maybe -> app_cfg_apply_state_params_lowconf | confianza baja | Aplica params de struct global a app_cfg_set_params_and_load_lowconf; mascara ~(1<<v2). Falta semantica de callee y caller, ambos sin resolver.
VERIFY 0xC8C0 | app_tbl_fill_0xfe_load12_maybe -> app_tbl_fill_0xfe_load12_lowconf | confianza baja | memfill 0xFE de 0x98 bytes + carga de 12 u16 en stride 8. Estructural claro, proposito no. Caller applyRfCorePatch podria indicar tabla de parche RF; sin confirmar.
VERIFY 0xC864 | app_time_floor_to_period_maybe -> timestamp_floor_to_period_store | confianza media | Divide timestamp64 entre periodo (obj+40), devuelve cociente y opcionalmente guarda cociente*periodo en obj+48. Se quita 'app_' (xref desde ROM). Falta: identificar el objeto/uso.
VERIFY 0xC68C | app_cfg_validate_crc_by_type_maybe -> app_proto_block_validate_crc | confianza media | Unico caller app_proto_state_machine lo usa tras descifrar bloque 26B; elige app_blk26_crc_valid o check_crcs segun blk[0]&0xE0. Falta semantica del tipo y 3er arg de check_crcs.
VERIFY 0xC5CC | rf_ram_cfg_copy_init_maybe -> rf_ram_cfg_copy_init_lowconf | confianza baja | memcpy 0x1F8B a RFC_RAM 0x21000448 + flags. Falta identificar la tabla y caller (thunk 0xDE90 sin xrefs).
VERIFY 0xC4A8 | app_time_schedule_next_period_maybe -> app_time_schedule_next_period_lowconf | confianza baja | next=obj[48]+n*obj[40], programa tick y guarda en obj+56. Unico caller es trampolin ROM 0x1001BF00 (indirecto via off_1314), nombre ROM dudoso; callee osal_timer_set_next_tick_lowconf.
VERIFY 0xC408 | app_state_reset_check_default_maybe -> app_state_reset_check_default_lowconf | confianza baja | Maquina de estados 28/7/3 sin semantica; thunk 0xDE84 sin xrefs; callee lowconf.
VERIFY 0xC3CC | sysbios_sched_obj_init_prio_mask_readyq_maybe -> sysbios_sched_obj_init_prio_mask_readyq_lowconf | confianza baja | Patron Swi/Task init (prio, mask, readyQ); tipo exacto sin confirmar; caller rf_control_maybe sin resolver.
VERIFY 0xC398 | hal_aon_rtc_ch0_cmp_irq_setup_maybe -> hal_aon_rtc_ch0_cmp_irq_setup | confianza media | Caller ROM Timer_postInit__I (indirecto); configura AON RTC CH0 compare y IntPendClear(0x14=AON_RTC_COMB). Falta decodificar bit-band exacto.
VERIFY 0xC364 | rf_rx_cmd_2b_cached_addr_timeout250_maybe -> rf_rx_cmd_2b_cached_addr_timeout250 | confianza media | Wrapper claro de rf_rx_cmd_post_wait_mailbox (len 2, timeout 250) usado en app_proto_state_machine case 9; el nombre describe parametros, no semantica de protocolo.
VERIFY 0xC294 | app_cmd_set_clock_period_maybe -> app_cmd_set_clock_period | confianza media | Callees firmes (save_with_crc alta, restart_scaled_period media) y caller app_cmd_dispatch_by_id; mecanica clara. Falta unidad/Clock concreto.
VERIFY 0xC260 | hal_flash_write_protect_17_sectors_maybe -> hal_flash_write_protect_17_sectors | confianza alta | Indirecta resuelta a ROM FlashProtectionSet(addr,1); sectores 0-14,30,31. Caller init.
VERIFY 0xC1F8 | app_nv_slot_clear_maybe -> app_nv_slot_clear_lowconf | confianza baja | Borrado de slot NV (<15) plausible, pero callees nv_flash_fill_range_rmw_lowconf y graphics_get_buffer_* (nombre sospechoso) sin confirmar.
VERIFY 0xC6EE | app_msg_copy26_post_event_maybe -> app_msg_copy26_post_event_lowconf | confianza baja | caller unico sin funcion (0xc6ec, MOV en flujo); globales sin nombrar; no se puede fijar el proposito
VERIFY 0xC0F6 | hal_pin_cfg_if_registered_maybe -> hal_pin_enable_both_edge_int_if_owner | confianza media | misma comprobacion de owner que hal_pin_setiocfg_if_owner con cfg 0x70000=BOTH_EDGES|INT_ENABLE (ioc.h, de memoria, no verificable en IDB)
VERIFY 0xC08C | hal_spin_wait_flag_then_ack_maybe -> hal_spin_wait_flag_then_ack_lowconf | confianza baja | unico caller aun provisional; registros AUX 0x400C8000/0x400CB019 sin identificar
VERIFY 0xC054 | app_clock_start_by_state_maybe -> app_clock_start_by_state_lowconf | confianza baja | mecanica clara (Clock_start por estado 28/25/7/otro) pero clocks sin identificar
VERIFY 0xC01C | app_time_accum_wrap_12h_maybe -> app_time_accum_wrap_12h_lowconf | confianza baja | wrap a 43200 pero unidad y globales sin confirmar
VERIFY 0xBFE4 | rf_rx_cmd_2b_cached_addr_timeout400_maybe -> rf_rx_cmd_2b_cached_addr_timeout400 | confianza media | wrapper verificado de rf_rx_cmd_post_wait_mailbox (len 2, to 400); caller app_proto_state_machine
VERIFY 0xBFAC | rf_rx_cmd_26b_cached_addr_maybe -> rf_rx_cmd_26b_cached_addr_timeout100000 | confianza media | wrapper verificado (len 26, timeout 100000); caller app_proto_state_machine; renombrado para incluir el timeout
VERIFY 0xBF3C | app_cmd_stop_clock_sleep_maybe -> app_cmd_stop_clock_sleep_lowconf | confianza baja | mecanica clara, comando 0xA0 y clock sin identificar
VERIFY 0xBECC | app_pkt_build_hdr_crc_maybe -> app_pkt_build_hdr_crc | confianza media | CRC en pkt+24 sobre [0..24) verificado contra pkt_crc16_ccitt_then_g4; significado de campos pendiente
VERIFY 0xBE94 | app_cfg_flush_to_flash_if_dirty_maybe -> app_cfg_flush_to_flash_if_dirty | confianza media | dirty-flag flush con 3 reintentos verificado en decompilacion; callee copy_mem_and_checkcrc ya nombrado
VERIFY 0xbe24 | rf_rx_cmd_9b_cached_addr_maybe -> rf_rx_cmd_9b_cached_addr_lowconf | confianza baja | Falta: que comando RF es (len 9, timeout 5100); su unico caller app_rf_tx_rx_retry_pkt9_handshake_maybe sigue en _maybe.
VERIFY 0xbd00 | ti_sysbios_family_arm_m3_Hwi_construct_checked_maybe -> ti_sysbios_family_arm_m3_Hwi_construct_checked | confianza media | Hwi_construct solo si dispatchTable[intNum] sigue en valor por defecto; devuelve obj o NULL. Caller: ti_sysbios_hal_Hwi_construct (SDK).
VERIFY 0xbc10 | rf_rx_cmd_6b_masked_addr_maybe -> rf_rx_cmd_6b_masked_addr_lowconf | confianza baja | Falta: identificar el comando RF (len 6, timeout 400) y el struct global de direccion; caller app_proto_state_machine.
VERIFY 0xbbd4 | rf_rx_cmd_26b_masked_addr_fixed_timeout_maybe -> rf_rx_cmd_26b_masked_addr_fixed_timeout_lowconf | confianza baja | Falta: identificar el comando RF (len 0x1A) y el timeout de off_BC08; caller app_proto_state_machine.
VERIFY 0xbb98 | app_cmd_parse_hdr_validate_maybe -> app_cmd_parse_hdr_validate_lowconf | confianza baja | Falta: semantica de los codigos 13/14/11 y del estado global; caller app_cmd_type_to_code_maybe sigue en _maybe.
VERIFY 0xbb20 | app_cmd_sleep_ms_a0_hdr_maybe -> app_cmd_sleep_ms_a0_hdr_lowconf | confianza baja | Falta: significado del tipo de cabecera 0xA0 y del Clock detenido; codigos 12/9 sin resolver.
VERIFY 0xbae4 | app_flag_set_if_byte_in_0x41_0x7f_maybe -> app_flag_set_if_byte_in_0x41_0x7f_lowconf | confianza baja | Falta: que representa dword_E184 y el flag; caller en 0xd38a sin funcion/nombre.
VERIFY 0xbaa8 | app_hw_init_run_fn_table_maybe -> app_hw_init_run_fn_table_lowconf | confianza baja | Falta: verificar en desensamblado (Hex-Rays lo marca noreturn por error) y el rol del pin y de la tabla off_E118; caller app_hw_init_thunk.
VERIFY 0xb9a8 | app_hf_osc_calibrate_notify_maybe -> app_hf_osc_calibrate_notify_lowconf | confianza baja | Falta: confirmar contra RF driver/power (callee hal_hf_osc_rtc_calibrate_lowconf tambien sin resolver); caller fsmSetupState.
VERIFY 0xb96c | hal_ddi_field_read_critical_maybe -> hal_ddi_field_read_critical_lowconf | confianza baja | Falta: identificar el campo DDI 0x34 y el flag global [56]; caller fsmSetupState.
VERIFY 0xB930 | hal_rf_core_regs_init_maybe -> hal_rf_core_regs_init_lowconf | confianza baja | registros RFC exactos sin identificar
VERIFY 0xB8F4 | app_temp_comp_poly_27c_maybe -> app_temp_comp_poly_27c | confianza media | polinomio con coef FCFG1 0x500010A4+0x2EC; verificado puntero
VERIFY 0xB838 | app_cfg_reload_copy18_post_event_maybe -> app_cfg_reload_copy18_post_event | confianza media | comportamiento verificado; proposito alto nivel desconocido
VERIFY 0xB7F8 | app_cfg_init_load_or_restore_maybe -> app_cfg_init_load_or_restore_lowconf | confianza baja | callees siguen _maybe; caller 0xd37e no es funcion
VERIFY 0xB7B8 | app_cmd_type_to_code_maybe -> app_cmd_type_to_code_lowconf | confianza baja | semantica de codigos y callee parse_hdr_validate sin resolver
VERIFY 0xB738 | app_obj_create_and_init_via_vfn_maybe -> app_obj_create_and_init_via_vfn_lowconf | confianza baja | objeto/servicio creado no identificado
VERIFY 0xB6F8 | app_pkt26_build_hdr_crc16_maybe -> app_pkt26_build_hdr_crc16 | confianza media | cabecera 26B + CRC16 en off 24; verificado
VERIFY 0xB4EC | hal_ssi_config_set_exp_clk_thunk_maybe -> hal_ssi_config_set_exp_clk_thunk_lowconf | confianza baja | callee sigue lowconf; confirmar SSIConfigSetExpClk
VERIFY 0xB4A8 | app_pkt9_validate_hdr_crc16_maybe -> app_pkt9_validate_hdr_crc16 | confianza media | validacion tipo/CRC/id; verificado
VERIFY 0xB464 | app_cfg_periodic_save_check_maybe -> app_cfg_periodic_save_check_lowconf | confianza baja | significado de contador/umbral desconocido
VERIFY 0xB420 | rf_rx_cmd_26b_masked_addr_maybe -> app_rf_rx_cmd_26b | confianza media | wrapper de rf_rx_cmd_post_wait_mailbox: RX 26 B, canal 2400+(x>>1) MHz; rol de protocolo no confirmado
VERIFY 0xB3DC | app_pkt_build_status_26b_maybe -> app_pkt_build_status_26b_lowconf | confianza baja | construye paquete 26 B + CRC16; faltan significado de campos y caller (app_pkt_build_by_state_26b_maybe) sin resolver
VERIFY 0xB354 | app_pin_clock_state_init_maybe -> app_pin_clock_state_init_lowconf | confianza baja | falta resolver pin/clock (app_clock_create_5000ticks_lowconf)
VERIFY 0xB310 | gfx_crc16_verify_stored_maybe -> gfx_crc16_verify_stored_lowconf | confianza baja | callee gfx_crc16_chunked_update_maybe sin resolver; falta saber que datos se verifican
VERIFY 0xB238 | app_rf_release_power_constraint_src0_maybe -> app_rf_release_power_constraint_src0 | confianza alta | wrapper directo de RF_releasePowerConstraint(src 0) del SDK
VERIFY 0xB1B4 | hal_fn_tbl_wait_sample_maybe -> hal_fn_tbl_wait_sample_lowconf | confianza baja | llamadas por tablas de punteros sin identificar
VERIFY 0xB170 | app_rx_ctx_reset_start_clock30_maybe -> app_rx_ctx_reset_start_clock30_lowconf | confianza baja | caller lowconf; semantica de ctx[1]/ctx[6] sin confirmar
VERIFY 0xB12A | app_pkt_type_to_index_maybe -> app_hdr_type_bits_to_index | confianza media | mapea bits 7:5 de cabecera a indice 0..8 (mecanico claro); semantica del tipo no confirmada
VERIFY 0xB00E | app_pkt_copy_11b_post_event_10000_maybe -> app_pkt_copy_11b_post_event_10000_lowconf | confianza baja | caller 0xB00C no es funcion resuelta; falta origen del paquete y rol del Event 0x10000
VERIFY 0xAF7C | app_rx_ctx_poll_retry_count_maybe -> app_rx_ctx_poll_retry_count_lowconf | confianza baja | caller lowconf; falta significado de nibble 4 y estado 17
VERIFY 0xAE90 | ti_auto_init_copy_table_maybe -> ti_auto_init_copy_table | confianza media | patron __TI_auto_init copy table; handler table apunta a lz/copy/zero; caller ti_auto_init_maybe
VERIFY 0xAE44 | rf_rx_cmd_26b_to_buf_maybe -> rf_rx_cmd_26b_to_buf | confianza media | wrapper de rf_rx_cmd_post_wait_mailbox len 26; usado en estado 17 de app_proto_state_machine
VERIFY 0xADF8 | app_nv_state_reset_rebuild_maybe -> app_nv_state_reset_rebuild_lowconf | confianza baja | falta confirmar que la tabla es NV y semantica de 0xFE/slot; caller tambien lowconf
VERIFY 0xADAC | app_cfg_key16_update_flag_maybe -> app_cfg_key16_update_flag_lowconf | confianza baja | falta identidad del bloque de 16 B y significado de flags; caller lowconf
VERIFY 0xAB84 | app_cfg_load_validate_crc_retry3_maybe -> app_cfg_load_validate_crc_retry3 | confianza media | copy 38B + crc16_ccitt 36B x3 reintentos + campos no nulos; semantica exacta del cfg no determinada
VERIFY 0xAB34 | app_slot_check_reset_state_maybe -> app_slot_check_reset_state_lowconf | confianza baja | falta identidad de la estructura global y semantica del codigo 2; caller aun maybe
VERIFY 0xAA44 | app_mode_combo_validate_maybe -> app_mode_combo_validate_lowconf | confianza baja | falta semantica del byte global de nibbles y del codigo -103
VERIFY 0xA9F4 | rf_run_schedule_cmd_mode_params_maybe -> rf_run_schedule_cmd_mode_params | confianza media | RF_runScheduleCmd + rf_cmdq_idle_stop_timers; comportamiento claro, cmd ids de las RF_Op sin identificar
VERIFY 0xA94C | app_minmax_track_run_cb_list_maybe -> app_minmax_track_run_cb_list_lowconf | confianza baja | falta identificar la magnitud min/max y la lista de callbacks; caller aun maybe
VERIFY 0xA8F8 | app_aes_block16_inplace_maybe -> app_aes_block16_inplace_lowconf | confianza baja | depende de crypto_aes_op5_single_block_lowconf (sin resolver); falta sentido cifrar/descifrar y rol de clave
VERIFY 0xA744 | app_rf_set_chan0_then_sleep_maybe -> app_rf_set_chan0_then_sleep_lowconf | confianza baja | Pone canal RF 0 y duerme 4000*global; unico caller (app_main_task_entry_maybe) aun sin resolver. Falta: proposito en el flujo principal.
VERIFY 0xA6EC | app_pkt_build_cfg8_words_26b_maybe -> app_pkt_build_cfg8_words_26b_lowconf | confianza baja | Paquete 26B (tipo 64/3, 8 palabras stride 10, CRC16). Falta: semantica de la tabla y del tipo; caller app_pkt_build_by_state_26b_maybe sin resolver.
VERIFY 0xA4DC | hal_pin_release_io_maybe -> hal_pin_release_io | confianza media | Libera pin de la mascara a1+4 y restaura IO por defecto (PINCC26XX_setIoCfg/Mux); caller drv_pin_close (nombrado) encaja con cierre/remocion de pines.
VERIFY 0xA424 | hal_lookup_by_id_9_maybe -> hal_lookup_by_id_9_lowconf | confianza baja | Tabla de 9 valores por id (12,22,26,29,30,36,41,42,43). Falta: que tabla es; unico caller es Hwi_HwiProxy startupDone (nombre dudoso).
VERIFY 0xA3C8 | rf_tx_cached_pkt_26b_maybe -> rf_tx_cached_pkt_26b_lowconf | confianza baja | TX de paquete 26B de buffer global (bswap32 + setup canal + rf_prop_tx_adv_run_sync); loop infinito si falla. Falta: caller app_rf_tx_rx_retry_pkt9_handshake_maybe y callee setup_chan lowconf sin resolver.
VERIFY 0xA0D4 | app_pkt_build_8words_26b_maybe -> app_pkt_build_8words_26b_lowconf | confianza baja | Paquete 26B (tipo 5, 8 palabras stride 10, CRC16). Falta: semantica de campos; caller app_pkt_build_by_state_26b_maybe sin resolver.
VERIFY 0xA074 | app_led_pattern_rotate_nibbles_repeat_maybe -> app_led_pattern_rotate_nibbles_repeat_lowconf | confianza baja | Rota nibbles de 4 bytes del patron LED y lo reproduce N veces; callees play_sem_pend/abortable aun _maybe. Falta: resolver esos dos y el significado de los campos.
VERIFY 0x9DBC | gfx_crc16_chunked_update_maybe -> gfx_crc16_chunked_update_lowconf | confianza baja | CRC16-CCITT acumulado por bloques de 1024B; llama gfx_buffer_write_clamped (nombre sugiere escritura, no lectura) y a2==200 caso especial con relleno 0xFE. Falta: confirmar direccion del acceso (lectura/escritura) y semantica de 200; caller gfx_crc16_verify_stored es lowconf.
VERIFY 0x9BC8 | app_temp_min_track_filter_maybe -> power_temp_min_track_filter_lowconf | confianza baja | Lee AONBatMonTemperatureGetDegC, mantiene minimo con decaimiento por tiempo (AON_RTC_SEC) sobre globals; caller power_sleep (rutina de drivers de energia, prefijo app_ era erroneo). El comentario Gepetto previo (CCM) era incorrecto y se descarta. Falta: identificar la rutina SDK (posible calibracion/recharge adjust) y los campos de la struct global.
VERIFY 0x9A90 | app_slot_poll_post_event_8000_maybe -> app_slot_poll_post_event_8000_lowconf | confianza baja | Si slot OK y ringbuf con pendientes postea Event 0x8000; si no reinicia reloj. Falta: callees slot_check_reset_state y ringbuf_has_pending siguen lowconf y caller app_main_task_entry_maybe sin resolver.
VERIFY 0xABD0 | app_led_apply_mask_zero_maybe -> lit_ptr_g_cfg_block | confianza alta | no era funcion: literal pool (dword 0x20002A78, puntero al bloque cfg de 38B) mal creado como func; se borro la func y se marco dword. Funcion real en 0xABD4 = app_led_apply_mask
VERIFY 0xA694 | app_cmd_p_r_led_sem_post_maybe -> app_cmd_p_r_led_sem_post_lowconf | confianza baja | handler de cmd ASCII p/r (LEDs + post semaforos); faltan tareas destino de los semaforos y semantica de p/r
VERIFY 0xA640 | app_event32_set_clock_period_maybe -> app_cmd_0x5A_clock_period_from_idx5 | confianza media | cmd id 90: (byte&~0x1F)==0x20, periodo=30*((byte&0x1F)+1), reinicia Clock; falta saber que Clock es
VERIFY 0xA014 | app_params_load_validate_crc_retry3_maybe -> app_params_load_validate_crc_retry3 | confianza media | 21B flash, CRC16 sobre 19B, 3 intentos, defaults si falla; callees defaults/sanitize aun lowconf
VERIFY 0x9F4C | epd_screen_config_globals_init_maybe -> epd_screen_config_globals_init | confianza media | setup_EPD_Screen + copia EPD_type/width/height a globales; 2 globales derivados sin resolver
VERIFY 0x9E84 | app_cmd_0xC0_set_params_event_80_maybe -> app_cmd_0xC0_set_params_event_80_lowconf | confianza baja | falta resolver callee app_cfg_set_params_and_load_lowconf y consumidor del Event 0x80
VERIFY 0x99C0 | app_threshold_hysteresis_flags_update_maybe -> hal_sysctrl_dcdc_voltage_conditional_control | confianza alta | coincide con driverlib SysCtrl_DCDC_VoltageConditionalControl: AON_BATMON_BAT, umbral ALT_DCDC_VMIN+28, bits DCDC_EN/ACTIVE de AON_SYSCTL_PWRCTL
VERIFY 0x9954 | app_aes_decrypt_block16_by_key_sel_maybe -> app_aes_decrypt_block16_by_key_sel_lowconf | confianza baja | falta confirmar direccion cifrar/descifrar (callee crypto_aes_op5 lowconf) y tabla de claves
VERIFY 0x98E8 | app_params_62b_crc_valid_not_blank_maybe -> app_params_62b_crc_valid_not_blank | confianza media | 62B flash, CRC16 sobre 60B, 3 intentos, y no vacio/no patron constante; falta saber que es el bloque
VERIFY 0x9810 | app_pkt_type_matches_state_maybe -> app_pkt_type_matches_state_lowconf | confianza baja | faltan significado de estados 9..17 y campo type; caller app_rx_pkt_state_transition_maybe pendiente
VERIFY 0x97a4 | app_crypto_try_acquire_power_maybe -> app_crypto_try_acquire_power_lowconf | confianza baja | Hwi flag + Power_setConstraint(2)+dependency(14); falta confirmar que 14 sea CRYPTO; caller lowconf
VERIFY 0x96c8 | app_state_countdown_step_maybe -> app_state_countdown_step_lowconf | confianza baja | falta semantica del countdown; caller y callee pendientes
VERIFY 0x9578 | app_pkt_build_bitmap_26b_maybe -> app_pkt_build_bitmap_26b_lowconf | confianza baja | falta formato del paquete; caller y callee pendientes
VERIFY 0x9508 | app_led_pattern_play_sem_abortable_maybe -> app_led_pattern_play_sem_abortable | confianza media | patron LED con pend de semaforo, aborta si se senala; unidad x3000 sin verificar
VERIFY 0x9494 | app_rf_tx_rx_retry_pkt9_handshake_maybe -> app_rf_tx_rx_retry_pkt9_handshake_lowconf | confianza baja | depende de callees RF y countdown lowconf; semantica del handshake desconocida
VERIFY 0x9420 | rtc_aon_wakeup_event_arm_isr_hook_maybe -> rtc_aon_wakeup_event_arm_isr_hook_lowconf | confianza baja | hipotesis Timer start RTC del TimerProxy; sin confirmar contra SDK
VERIFY 0x93ac | app_cfg_tables_patch_nibble_maybe -> app_cfg_tables_patch_nibble_lowconf | confianza baja | magic 0x1820, registro fuente y global comparado sin identificar (posible parche overrides RF)
VERIFY 0x9334 | app_pkt_build_by_state_26b_maybe -> app_pkt_build_by_state_26b | confianza media | dispatcher por estado global; caller firme; sub-builders aun pendientes
VERIFY 0x92bc | app_pkt_build_ack_mask_26b_maybe -> app_pkt_build_ack_mask_26b_lowconf | confianza baja | ack/mascara es hipotesis; falta semantica de estado 3 y valor 25
VERIFY 0x9244 | app_pkt_build_crc16_maybe -> app_pkt_build_cached_26b_seq_crc16 | confianza media | pkt 26B hdr 0x70 + seq + payload16 + CRC16-CCITT a buffer cacheado; callees firmes
VERIFY 0x8FE4 | app_rx_session_reset_alloc_slot_maybe -> app_rx_session_reset_alloc_slot_lowconf | confianza baja | caller unico aun _maybe y callees lowconf; propósito del buffer 0x2EE sin confirmar
VERIFY 0x8974 | app_pkt_validate_crc_restart_clock_maybe -> app_pkt_validate_crc_restart_clock_lowconf | confianza baja | mecanica clara pero semantica del paquete y 2 callees lowconf; no se asciende
VERIFY 0x88F0 | app_cfg_load_verify_crc16_maybe -> app_cfg_load_verify_crc16 | confianza media | callees todos firmes (crc16_ccitt, check_bytes, copy_bytes_A_to_B); mecanica inequivoca; destino de las globales sin tipar
VERIFY 0x8868 | app_nv_slot_prepare_and_load_cfg_maybe -> app_nv_slot_prepare_and_load_cfg_lowconf | confianza baja | varios callees lowconf/maybe; semantica global no confirmada
VERIFY 0x87E0 | app_rf_open_radio_cfg_b_maybe -> app_rf_open_radio_cfg_b | confianza media | callees y caller firmes; par con cfg_a ya firme; semantica de pines/modo no confirmada
VERIFY 0x8758 | app_trimmed_mean10_apply_offsets_maybe -> app_trimmed_mean10_apply_offsets | confianza media | Media recortada de 10 muestras u8 ((suma-min-max)/8) + offsets signo-magnitud (bit7=neg) a dos globales; comportamiento claro, magnitud fisica/sensor sin identificar
VERIFY 0x852C | app_tasks_construct_maybe -> app_tasks_construct | confianza alta | Construye dos tareas TI-RTOS via Task_Params__init + Task_construct (stack 1024/5120, prio 2/1); llamada desde app_main_init_and_start_bios
VERIFY 0x82F4 | app_clock_restart_cfg_timeout_maybe -> app_clock_restart_cfg_timeout_lowconf | confianza baja | Clock_stop + setTimeout calculado desde campos de config; decompilacion con JUMPOUT(0x835E) (tail sin resolver). Falta: identificar que Clock es (g_ del handle), semantica de los campos de config y el final de la funcion
VERIFY 0x81D0 | app_state_advance_and_run_proto_maybe -> app_state_advance_and_run_proto_lowconf | confianza baja | Segun estado actual (7->8, 25->26, 28->29, otro->4) para un Clock, escribe nuevo estado, llama app_time_accum_wrap_12h_lowconf y app_proto_state_machine. Falta: semantica de los estados del protocolo, que Clock es cada uno, y que dispara app_cfg_set_params_and_load_lowconf (ambos callees aun lowconf)
VERIFY 0x813C | app_gfx_buffer_exec_cmds_maybe -> app_gfx_buffer_exec_cmds | confianza media | Interprete de comandos sobre buffer: lee opcode u8 con gfx_buffer_write_clamped, 0x76 guarda offset+2 bytes, 1..0x11 despacha por tabla de handlers, otro -> error (-1). Devuelve true si termina sin error. Tabla de handlers sin nombrar
VERIFY 0x80A8 | hal_ssi_pins_ioc_configure_maybe -> hal_ssi_pins_ioc_configure | confianza alta | Mapea DIOs rx/tx/fss/clk a IOC_PORT_MCU_SSI0_{RX,TX,FSS,CLK}=9..12 o SSI1=33..36 segun base (0x40000000=SSI0); -1 = pin no usado. Coincide con ioc.h del SDK; caller hal_ssi_master_init
VERIFY 0x8014 | hal_reg_write3_wait_ready_maybe -> hal_reg_write3_wait_ready_lowconf | confianza baja | Escribe 0x49,0xFB,1 en 3 registros consecutivos esperando ready con IRQ deshabilitadas. Falta: identificar periferico (posible AUX/ADI por caller hal_aux_adc_sample_read_maybe, que sigue _maybe) y resolver bases de off_8094/off_80A0/off_80A4
VERIFY 0x7EE4 | app_epd_show_selected_image_maybe -> app_epd_show_selected_image | confianza media | Si cambia el slot seleccionado recarga config; obtiene buffer grafico del slot (tabla 10 B/entrada) con get_graphics_buffer, rellena EPD_Screen_config y llama epd_refresh_display_sequence; para/reinicia Clock; sin buffer -> error 2. Callees app_cfg_* aun lowconf
VERIFY 0x7E4C | app_led_pattern_play_sem_pend_maybe -> app_led_pattern_play_sem_pend | confianza media | Reproduce patron de LEDs por nibbles (app_led_apply_mask / app_led_set_three_on_lowconf) esperando con Semaphore_pend (timeout 3000*N ticks); devuelve 1 si termina el patron, 0 si el semaforo se activa (abort). Unidad exacta de los timeouts sin confirmar
VERIFY 0x7DB4 | app_bitmap_collect_set_bits_maybe -> app_bitmap_collect_set_bits | confianza media | Recorre bitmap global desde cursor guardado hasta upToIdx y vuelca en out hasta 10 indices u16 (base 1) de bits activos; actualiza cursor global; ret n indices. Mecanica clara; significado del bitmap (bloques pendientes/recibidos?) sin confirmar, caller app_pkt_build_bitmap_26b_lowconf
VERIFY 0x7D1C | app_cfg_defaults_init_maybe -> app_cfg_defaults_init | confianza media | Inicializa bloque de config (0x56 B) con defaults (id 4B x4, relleno 0x55) y lo valida con app_cfg_load_verify_crc16; si falla limpia nibble y rellena 0xFE. Único caller 0xd386 sin función definida.
VERIFY 0x7AB4 | app_cfg_blob_validate_and_scan_maybe -> app_cfg_blob_validate_and_scan_lowconf | confianza baja | Valida CRC del bloque (ret 15 si falla), para Clock, recorre entradas de 4B comparando con constantes (check_bytes); ret 36. Falta: significado de las constantes de comparación (off_7B44/7B48/7B4C), formato del paquete y resolver callee app_version_change_reset_wait_restart_clock_maybe. Caller: app_proto_state_machine.
VERIFY 0x7844 | app_factory_reset_state_maybe -> app_factory_reset_state | confianza media | Borra región app en flash, reinicia tablas de slots EPD, rellena buffers 0xFE/0, recarga config con reintento CRC y resetea estado. Algunos callees siguen lowconf, pero el propósito global (reset de estado persistente) es claro. Caller: app_main_task_entry_maybe.
VERIFY 0x766C | ti_auto_init_maybe -> ti_auto_init | confianza alta | Equivalente a __TI_auto_init del runtime TI: copy table, procesa cinit con handlers, llama xdc_runtime_Startup_exec y recorre pinit (constructores). Caller: trampolín de boot.
VERIFY 0x75C8 | app_auth_token_verify_aes_crc_maybe -> app_auth_token_verify_aes_crc_lowconf | confianza baja | Repite *token x4 en 16B, lo cifra con crypto_aes_op4_single_block_lowconf (clave dword_7664), CRC16-CCITT del bloque + 4B globales, compara 2B con token+4. Falta: semántica del retorno (devuelve 1 si a2/a3==0), origen de la clave y de los 4B globales, y si es auth real o checksum. Caller: app_rx_pkt_cmd_handle_maybe.
VERIFY 0x73D0 | hal_early_init_setup_trim_device_maybe -> hal_boot_trim_device | confianza media | Init temprana de HW (patrón Boot_trimDevice del SYS/BIOS cc26xx): halt si chip class != 3, SetupTrimDevice con valor de CCFG, ajusta registros de reloj/potencia y espera a que un registro llegue a 0. Caller: boot_trim_setup_canary_check_lowconf.
VERIFY 0x7320 | app_version_change_reset_wait_restart_clock_maybe -> app_version_change_reset_wait_restart_clock_lowconf | confianza baja | Si cambia version/id recibido (bytes en off_73B8+1/+2 vs globales): borra región app, resetea tablas, rellena 0xFE; luego Task_sleep hasta N s y reinicia Clock con timeout 500*x+3000. Falta: qué son version/id en el protocolo, significado del tiempo de espera, y callees aún lowconf. Único caller: app_cfg_blob_validate_and_scan_lowconf (también lowconf).
VERIFY 0x71BC | app_rf_adv_burst_or_sync_step_maybe -> app_rf_adv_burst_or_sync_step_lowconf | confianza baja | Paso de máquina de estado RF: en modo 1 envía hasta 5 ráfagas (app_rf_send_pkt_repeat / app_rf_send_block_pkt26_maybe) y para timers de cola RF; si no, avanza contador mod 4 y envía paquete de config (0x84 EPD screen cfg / 0x81 cfg 26B). Falta: semántica de modos, significado de 0x81/0x84 y de los campos off_726C+0x11/0x12; varios callees lowconf. Caller: app_main_task_entry_maybe.
VERIFY 0x7108 | app_pkt26_params_handle_maybe -> app_pkt26_params_handle_lowconf | confianza baja | Handler de paquete de 26B: copia, valida 2B de cabecera (check_bytes), llama app_params_update_post_sem_lowconf, compara índice y postea Event 128; guarda error 1/2; ret 17. Falta: formato del paquete 26B (campos +0x0C/+0x10), significado del Event 128 y de los índices; callee lowconf. Caller: app_rx_pkt_cmd_dispatch_aes_auth_lowconf.
VERIFY 0x6EE4 | app_rf_send_block_pkt26_maybe -> app_rf_send_block_pkt26 | confianza media | Construye paquete de 26B (cabecera 0x87, id 4B, índice de bloque, 16B leídos de flash 0x1DC00+16*(idx-1)+4*off, CRC16-CCITT) y lo envía `repeat` veces con rf_run_schedule_cmd_set_params; cuelga (while 1) si falla. Callees todos nombrados. Falta solo el significado del contenido del bloque. Caller: app_rf_adv_burst_or_sync_step_lowconf.
VERIFY 0x6a7c | hal_aux_regs_write_seq_busywait_maybe -> hal_aux_regs_write_seq_busywait_lowconf | confianza baja | Secuencia de escrituras a regs AUX con IRQ off y busy-wait; caller (hal_aux_adc_sample_read_maybe) tambien sin resolver, periferico/registros sin confirmar. Falta: identificar registros (AUX ADI/ANAIF) y confirmar contra driverlib.
VERIFY 0x69b8 | app_rf_rx_cfg_pkt_apply_and_run_maybe -> app_rf_rx_cfg_pkt_apply_and_run_lowconf | confianza baja | Copia 18 bytes de cfg de un pkt (a2+6) a buffer global, actualiza contador/canal y lanza rf_prop_tx_adv_run_sync; si falla RF_close+reabre. Callees clave aun _lowconf; falta semantica de campos y del cmd. Caller: app_proto_state_machine.
VERIFY 0x682c | rf_rx_cmd_6b_masked_addr_to_buf_maybe -> rf_rx_cmd_6b_masked_addr_to_buf_lowconf | confianza baja | Mecanica clara (post cmd RX, Mailbox_pend 400, copia 7B a a2, ret 0/4) pero cmd 0x6B no confirmado contra SDK y varios callees aun _lowconf; falta rol en el protocolo. Caller: app_proto_state_machine.
VERIFY 0x675c | rf_init_rtos_objects_maybe -> rf_init_rtos_objects | confianza media | Construye Mailbox(5x20B), 3 Semaphores y 1 Event de SYS/BIOS sobre objeto global del driver RF (equivalente a parte de RF_init); callees todos SYS/BIOS, caller app_main_init_and_start_bios.
VERIFY 0x65b4 | rf_control_maybe -> rf_control | confianza media | Switch ctrl 0..6 bajo Hwi disable: set power constraint/release (src 128), Hwi priorities 25/26, config de handle; encaja con RF_control del driver RF TI (RF_CTRL_*). Codigos de retorno 131/3/0 no cotejados con el enum RF_Stat del SDK; un callee aun _lowconf.
VERIFY 0x640c | rf_post_timed_cmd_rx_or_tx_maybe -> rf_post_timed_cmd | confianza media | Rellena una de dos RF_Op globales (mode 2/3 una, resto la otra) con buffers/params, startTime=RF_getCurrentTime()+40*a6 y llama RF_postCmd prio normal. Callees solo SDK; no se confirma si es RX o TX, por eso se quita rx_or_tx del nombre.
VERIFY 0x60a4 | app_event_flags_dispatch_maybe -> app_event_flags_dispatch_lowconf | confianza baja | Despacha bitmask de eventos: bit2 LED off+sleep 3s, bit0 tx cfg pkt, bit3 stop clock+Event_post 8, bit1 sanitize params+Semaphore_post, nibble alto set params+Event_post 0x80 (numeracion de bits corregida vs comentario previo). Casi todos los callees son _lowconf; falta significado de cada evento. Caller app_main_task_entry_maybe.
VERIFY 0x1f264 | crt_c_int00_boot_maybe -> crt_c_int00_boot | confianza media | Patron de _c_int00 del RTS de TI: sys_boot_device_init, fija SP global, cinit/pinit, main, exit. Sin xrefs (reset_handler en 0xb280 no lo llama; posible codigo muerto/alternativo). Callee crt_call_main_with_args sigue _lowconf.
VERIFY 0x1f222 | app_global_ptr_prev_slot_set_maybe -> app_global_ptr_prev_slot_set_lowconf | confianza baja | Setter *(off_1F22C-1)=arg; sin xrefs ni contexto. Falta: saber quien usa el slot en 0x20002028 (posible RTS/libc lock o atexit).
VERIFY 0x1f21c | app_global_ptr_slot_set_maybe -> app_global_ptr_slot_set_lowconf | confianza baja | Setter *off_1F22C=arg (0x20002028); sin xrefs ni contexto. Falta: identificar el slot global y su lector.
VERIFY 0xddcc | app_stub_ret_minus1_maybe -> app_stub_ret_minus1_lowconf | confianza baja | stub ret -1 en tabla de handlers de paquetes 0x8ac; falta confirmar semantica en el dispatcher
VERIFY 0x64e0 | power_idle_policy_enter_standby_maybe -> PowerCC26XX_standbyPolicy | confianza alta | coincide con policyFxn del SDK: constraint mask, Clock_getTicksUntilInterrupt/setTimeout, Power_sleep, VIMS, fallback WFI; ref desde config Power en RAM
VERIFY 0x5608 | rf_cpe_int_handler_dispatch_cmdq_v2_maybe -> rf_hwi_cpe0_active_handler | confianza media | CPE int get&clear, mueve cmd a done-queue, Swi_or, encadena/despacha por doorbell; patron RF_hwiCpe0Active, RF.c no verificado linea a linea
VERIFY 0x797c | rf_cpe_int_handler_dispatch_cmdq_maybe -> rf_hwi_cpe0_resume_cmdq_lowconf | confianza baja | reanuda cmdq con power constraint; falta identificar estado comparado off_7A0C y rol exacto
VERIFY 0xddc6 | app_busy_flags_clear_7_ret_maybe -> app_busy_flags_clear_7_ret_lowconf | confianza baja | wrapper de app_busy_flags_clear_and_notify_lowconf(7); callee sin resolver, usado como callback desde RAM 0x200027ec
VERIFY 0xdd20 | app_global_flag_set_ret1_maybe -> app_global_flag_set_ret1_lowconf | confianza baja | callback de Clock: byte 0x20004106=1; flag leido por app_proto_state_machine; semantica del flag sin resolver
VERIFY 0xdd14 | app_global_flag_clear_ret0_maybe -> app_global_flag_clear_ret0_lowconf | confianza baja | callback de Clock: byte 0x20004107=0; flag leido por app_proto_state_machine; semantica sin resolver
VERIFY 0xdc38 | app_event8_post_a_maybe -> app_event8_post_a_lowconf | confianza baja | Event_post(0x20000218,8); en tabla de callbacks junto a timeout 0x186A0; falta confirmar origen (Clock?) y distinguir a/b/c
VERIFY 0xdbf8 | app_event8_post_b_maybe -> app_event8_post_b_lowconf | confianza baja | idem a; gemela
VERIFY 0xdbe8 | app_event8_post_c_maybe -> app_event8_post_c_lowconf | confianza baja | idem a; gemela
VERIFY 0xd710 | app_counter_inc_event8_post_maybe -> app_counter_inc_event8_post_lowconf | confianza baja | ++dword_2000412C + Event_post(8); contador leido por app_cfg_periodic_save_check_lowconf; falta unidad/periodo y disparador
VERIFY 0xD64C | app_rf_release_cmdq_constraint_if_idle_maybe -> rf_clock_cb_release_cmdq_constraint_if_queue_empty | confianza media | Callback de Clock construido en rf_open_instance (+0x78); si los dos indices i16 de la cola coinciden (vacia) llama RF_releasePowerConstraint(RF_PowerConstraintCmdQ).
VERIFY 0xD5A4 | app_swi_or_after_store_maybe -> pin_hwi_gpio_evflags_clear_swi_or | confianza alta | ISR (Hwi, int 16 GPIO edge) registrada en pin_init: lee GPIO_EVFLAGS31_0, escribe el mismo valor en el alias de borrado y hace Swi_or(pinSwi, flags); el Swi lo atiende app_swi_trigger_bit_dispatch_maybe (patron PINCC26XX_hwiIntFxn).
VERIFY 0xD334 | app_mailbox_post_cmd1_sub2_maybe -> app_clock_cb_mailbox_post_cmd1_sub2_lowconf | confianza baja | Callback del Clock one-shot de 100 ticks (app_clock_create_100ticks_lowconf): hace Mailbox_post(g mailbox 0x20000208, {1, byte2=2, a3, a4}, WAIT_FOREVER). FALTA: significado del mensaje tipo 1/sub 2 en app_proto_state_machine y proposito del reloj (timeout de protocolo?).
VERIFY 0xC65C | app_evt128_post_and_flags_maybe -> app_clock_cb_evt128_post_set_flag_lowconf | confianza baja | Callback del Clock creado en app_clock_create_and_store_handle: copia byte 0x20002B83[2]->[3], Event_post(evento app 0x20000218, mask 0x80), byte_2000411D=0, byte_20004121=1, ret 1. FALTA: significado del bit 0x80 del evento y de los flags 0x2000411D/4121 (quien los consume).
VERIFY 0xC2C8 | app_clock_cb_state_event_post_or_stop_maybe -> app_clock_cb_state_event_post_or_stop_lowconf | confianza baja | Callback de Clock: segun byte de estado (*off_C2F0): 1 -> Event_post(app evt, 0x1000); 2 -> Clock_stop(self handle); otro -> Event_post(app evt, 4). FALTA: que maquina de estados/evento es; callers (0x4e08, 0x4e4c) estan en codigo sin funcion definida.
VERIFY 0xB1F8 | app_swi_trigger_bit_dispatch_maybe -> pin_swi_dispatch_callbacks_by_trigger_bit | confianza media | Funcion de Swi construido en pin_init, activado por Swi_or desde pin_hwi_gpio_evflags_clear_swi_or: Swi_getTrigger -> mascara de pines; por cada bit activo i (< num entradas) llama al callback de la tabla de handlers (v1[i+37]) con (handle, i). Patron del driver PIN (callbacks por pin).
VERIFY 0xAA94 | app_rx_state_retry_event_post_maybe -> app_clock_cb_rx_state_retry_event_post_lowconf | confianza baja | Callback del Clock de app_clock_create_5000ticks_lowconf: si estado==1 hace Event_post(app evt,0x800) y cuenta reintentos (tras 4 pone contador=0 y flag=1); si estado en 3..6 pone flag de byte+? y flag=1. FALTA: nombre real de la maquina de estados (rx?) y significado de los flags; el 'rx' del nombre anterior no esta verificado.
VERIFY 0x89F8 | power_hf_osc_cal_clock_restart_maybe -> power_clock_cb_hf_osc_cal_restart_lowconf | confianza baja | Callback de Clock (creado en app_clocks_power_init_once_lowconf), con Hwi deshabilitado: si flag de calibracion pendiente, llama hal_hf_osc_rtc_calibrate_lowconf; si ok limpia flag y llama power_notify_clients(16); si no re-arma el Clock (50/tickPeriod ticks) y lo arranca. Encaja con el driver Power (PowerCC26XX) pero FALTA confirmar cual de sus callbacks es (callee hal_hf_osc_rtc_calibrate_lowconf aun sin firme) y el significado de notify 16.
VERIFY 0x85B8 | power_osc_src_switch_wait_maybe -> power_clock_cb_osc_src_switch_wait_lowconf | confianza baja | Callback de Clock (creado en app_clocks_power_init_once_lowconf): lee OSC_SourceGet(4); si es 2 o 3 escribe 2 campos DDI (0x30000000 @0x1C, 0x200 @9) y Power_releaseConstraint(2); si no re-arma el Clock con 1000 o 5000 / tickPeriod segun bits 22-23 de un registro y lo arranca. Encaja con espera de cambio de oscilador del driver Power; FALTA identificar registro/campos DDI y la constraint 2.
VERIFY 0xDE98 | j_hal_flash_erase_sector_led_indicated_maybe -> j_hal_flash_erase_sector_led_indicated | confianza alta | Thunk (veneer) puro a hal_flash_erase_sector_led_indicated (ya firme); xref desde nv_flash_fill_range_rmw_lowconf.
VERIFY 0xDDA0 | app_ctx_clear_byte8_ret0_maybe -> app_ctx_clear_byte8_ret0_lowconf | confianza baja | Callback de job (off_6408 en tabla de hal_periph_open_refcount_lowconf, junto al ISR crypto 0xcf9d): limpia byte+8 de **a3 y ret 0. Falta identificar struct del job y driver (CryptoCC26XX?).
VERIFY 0xD414 | sys_rtsgate_enter_noreturn_maybe -> ti_sysbios_BIOS_rtsLock | confianza alta | SYS/BIOS BIOS_rtsLock: key=RtsGateProxy_enter(gate); si count==0 guarda key; count++. Verificado en desensamblado y xrefs (tabla de punteros 0xd1f4).
VERIFY 0xD904 | app_refcount_dec_call_on_zero_maybe -> ti_sysbios_BIOS_rtsUnlock | confianza alta | SYS/BIOS BIOS_rtsUnlock: --count; si 0 -> RtsGateProxy_leave(gate,key). Par de ti_sysbios_BIOS_rtsLock; tabla 0xd1f8.
VERIFY 0xCF9C | hal_crypto_isr_clear_and_sem_post_maybe -> hal_crypto_hwi_isr | confianza media | ISR del driver Crypto: escribe 3 en CRYPTO_IRQCLR (0x40024788, verificado), marca flag RAM y hace Semaphore_post(ctx+100) si flag del hw-attr es 0. Se registra via Hwi_construct en hal_periph_open_refcount_lowconf (off_6404). Detalle del flag condicional sin confirmar.
VERIFY 0xC62C | app_rf_swi_or_hwi_post_maybe -> rf_swi_or_hwi_post_lowconf | confianza baja | Callback del driver RF (tabla 0x3760-0x3770 junto a hwiFxnHw, swiFxnFsm; referenciado desde rf_open_instance): si cond -> RF_setPowerConstraint + Hwi_post(0x19), si no Swi_or(swi,4). Falta mapear con RF.c del SDK (RF_postInternal/RF_ratCallback?) y el sentido de la condicion.
VERIFY 0xBB5C | app_evt2048_post_sem_pin13_on_maybe -> app_evt2048_post_sem_pin13_on_lowconf | confianza baja | Si flag==0: Event_post(2048), Semaphore_post, app_pin13_enable_set_lowconf(1), contador++. Callers/callees siguen lowconf (app_pin_clock_state_init_lowconf, tabla 0xb38c). Falta: funcion de DIO13 y significado del evento 2048.
VERIFY 0xAD60 | app_listener_evt4_clock_stop_standby_maybe -> rf_listener_evt4_clock_stop_standby_lowconf | confianza baja | Callback del driver RF (tabla 0x3770, ref. en rf_open_instance): si evt==4 y clock con timeout*factor<100: Clock_stop, Power_setConstraint(5), flag=1, Swi_or(4). Falta mapear evt 4 al enum (Power notify / RF_ClientEvent) y el rol del constraint 5 con el SDK.
VERIFY 0xA134 | power_rcosc_cal_wait_edge_maybe -> power_rcosc_cal_wait_edge_lowconf | confianza baja | Espera flanco (bit1 de registro, segun estado 2,3/6/9,4/7/10,12) y llama a power_rcosc_calibrate_state_machine_lowconf. Dispatch via power_op_dispatch_by_sel_lowconf (tabla 0xa1e0). Falta confirmar registros (AUX/AON) y estados con PowerCC26XX_calibrate del SDK; callee y caller siguen lowconf.
VERIFY 0x7B50 | rf_rat_channel_irq_cb_dispatch_maybe -> rf_rat_channel_irq_cb_dispatch | confianza media | Handler del driver RF para IRQ de canal RAT (canales 5-7): bajo Hwi disable busca el canal pendiente (bits 17-19 del campo +0xC0), deshabilita su interrupcion HW, limpia el flag, invoca el callback registrado del canal (args canal, 0, 0x8000000), libera RF_PowerConstraintRat si procede y hace Swi_or si quedan pendientes. Verificado por callees firmes (disable_RF_hardware_interrupt, RF_releasePowerConstraint) y tabla del driver en 0x3760. Layout exacto del struct RF no tipado.
VERIFY 0x5DE0 | app_main_task_entry_maybe -> app_task_prio1_entry_lowconf | confianza baja | Entry de tarea construida en app_tasks_construct (off_85B0: prio 1, stack 5120): solo llama a app_init_sequence_lowconf (noreturn). Es entry de tarea (alta) pero el rol (app principal vs. BLE/ICall) no se confirma; callees lowconf. Antes llamada app_main_task_entry_maybe.
VERIFY 0x266C | power_rcosc_calib_state_step_maybe -> power_rcosc_calib_state_step_lowconf | confianza baja | Maquina de estados 0-3 de calibracion RCOSC con compensacion de temperatura y escrituras DDI. Falta: contrastar con PowerCC26XX_calibrate del SDK; caller/callees siguen lowconf.
VERIFY 0x2C7C | app_img_chunked_rx_store_to_nv_maybe -> app_img_chunked_rx_store_to_nv | confianza media | Handler de tabla RX (0x8e8): chunks de imagen (opc. gzip), CRC16, XOR EPD y escritura en slot NV; callees firmes.
VERIFY 0x3CAC | app_rx_pkt_store_chunk20b_to_nv_maybe -> app_rx_pkt_store_chunk20b_to_nv_lowconf | confianza baja | Guarda bloques de 20B con bitmap de secuencia y Event_post 32/64. Falta: protocolo exacto y callees lowconf.
VERIFY 0x414C | app_img_single_rx_store_to_nv_maybe -> app_img_single_rx_store_to_nv | confianza media | Handler de tabla RX (0x8b8): imagen en una pieza (opc. gzip), CRC16, XOR EPD, slot NV nuevo; callees firmes.
VERIFY 0x51C8 | app_gfx_tlv_cfg_apply_maybe -> app_gfx_tlv_cfg_apply | confianza media | Recorre TLVs 1-5 (cfg21, cfg18, params, periodo de clock); todos los callees firmes. Falta semantica de cada parametro.
VERIFY 0x68F4 | hal_aux_adc_sample_read_maybe -> hal_aux_adc_convert | confianza media | Patron ADC_convert (pend sem, Power_setConstraint(2), secuencia AUX ADC, ajuste de temperatura opc.). Callees hal_* de bajo nivel siguen lowconf.
VERIFY 0x6CB4 | app_rx_pkt_cmd_handle_maybe -> app_rx_pkt_cmd_handle_lowconf | confianza baja | Handler RX por tipo (0xE1 AES token, 0x1E/0x2D cfg con CRC, bitmask->dispatch). Falta protocolo y app_auth_token_verify_aes_crc_lowconf.
VERIFY 0x6D70 | app_rx_cmd_wait_slot_sem_short_maybe -> app_rx_cmd_wait_slot_sem_short_lowconf | confianza baja | Espera semaforo con timeout 1000*t tras mascara de slot. Falta que libera el semaforo y estados de app_map_id_to_state_lowconf.
VERIFY 0x6F9C | app_rx_cmd_wait_slot_sem_long_maybe -> app_rx_cmd_wait_slot_sem_long_lowconf | confianza baja | Hermana de la short; mismos pendientes.
VERIFY 0x77A8 | ti_sysbios_family_timer_start_oneshot_maybe -> hal_timer_open_start_oneshot_lowconf | confianza baja | Open/start oneshot de timer HW (patron GPTimer, no sysbios; prefijo anterior engañoso). Falta identificar registros y app_struct_init_default_lowconf.
VERIFY 0x78E0 | app_rx_slot_match_mask_update_maybe -> app_rx_slot_match_mask_update_lowconf | confianza baja | Compara 8 pares de 2B con tabla de slots y actualiza mascara/estado. Falta semantica de slots.
VERIFY 0x7C84 | app_rx_pkt_state_transition_maybe -> app_rx_pkt_state_transition_lowconf | confianza baja | Transicion de estado RX segun tipo de paquete (ret 22/17). Falta enum de estados; callees lowconf.
VERIFY 0x1e9d8 | lz_decompress_flagbits_maybe -> ti_cinit_lzss_decompress | confianza alta | handler lzss de la tabla cinit TI (0x1F5AC), usado por ti_cinit_pinit_run/ti_auto_init_process_tables
VERIFY 0x1e1ca | hal_board_gpio_pins_init_maybe -> hal_board_gpio_pins_init | confianza media | init de ~25 DIO; sin xrefs, falta confirmar caller
VERIFY 0xdea4 | app_stub_ret36_a_maybe -> app_stub_ret36_a_lowconf | confianza baja | stub return 0x24 en tabla de punteros 0x7E0; falta rol del slot/significado de 0x24
VERIFY 0xdea0 | app_stub_ret36_b_maybe -> app_stub_ret36_b_lowconf | confianza baja | stub return 0x24, slot 0x7D8; falta rol del slot
VERIFY 0xde9c | app_stub_ret36_c_maybe -> app_stub_ret36_c_lowconf | confianza baja | stub return 0x24, slot 0x7EC; falta rol del slot
VERIFY 0xde94 | j_app_state_init_from_default_copy_maybe -> j_app_state_init_from_default_copy_lowconf | confianza baja | thunk a target lowconf; ref en RAM 0x200044BC
VERIFY 0xde90 | j_rf_ram_cfg_copy_init_maybe -> j_rf_ram_cfg_copy_init_lowconf | confianza baja | thunk a target lowconf; ref en RAM 0x200044AC
VERIFY 0xde8c | app_stub_ret0_maybe -> app_stub_ret0_lowconf | confianza baja | stub return 0; ref en RAM 0x20003EAC; falta rol de la tabla
VERIFY 0xde84 | j_app_state_reset_check_default_maybe -> j_app_state_reset_check_default_lowconf | confianza baja | thunk a target lowconf; slot 0x814
VERIFY 0xdda8 | app_stub_ret_minus2_maybe -> app_stub_ret_minus2_lowconf | confianza baja | stub return -2; slot 0x9AC junto a hal_aux_adc_convert/get_temp; falta rol del slot
VERIFY 0x86D0 | hal_aux_adc_open_maybe -> hal_adc_cc26xx_open | confianza media | Equivale a ADCCC26XX_open: Hwi disable, isOpen(obj+16)=1, refcount+semaforo global, AUXWUCClockEnable x2, drv_pin_open. Entrada de la tabla de funciones ADC (0x9a8), junto a convert y close(0xdd88).
VERIFY 0x8A7C | app_cfg_pkt_crc_verify_clear_a_maybe -> app_cfg_pkt_crc_verify_clear_a_lowconf | confianza baja | Handler de paquete en tabla 0x8c0-0x8f0 (dispatch por comando). Verifica 2 CRC16 y borra región cfg. Falta: identificar la tabla/dispatcher y el ID de comando, y el significado de la estructura cfg.
VERIFY 0x8AFC | app_cfg_pkt_crc_verify_clear_b_maybe -> app_cfg_pkt_crc_verify_clear_b_lowconf | confianza baja | Handler de paquete en tabla 0x8c0-0x8f0 (dispatch por comando). Verifica 2 CRC16 y borra región cfg. Falta: identificar la tabla/dispatcher y el ID de comando, y el significado de la estructura cfg.
VERIFY 0x8B7C | app_state_reset_defaults_and_post_events_maybe -> app_state_reset_defaults_and_post_events_lowconf | confianza baja | Handler en tabla de comandos (0x8ec). Reinicia parámetros por defecto, recarga bloques 21 y 18, 3x Event_post(0x20000), reinicia clock. Falta: callees aún lowconf (app_params_defaults_init, blk21/blk18) y el ID de comando; propósito (¿factory reset?) sin confirmar.
VERIFY 0x8E70 | app_cfg_pkt_store_validate_crc_maybe -> app_cfg_pkt_store_validate_crc_lowconf | confianza baja | Handler en tabla (0x8d4): lee 0x25 B, marcadores 2/3 + CRC16, copia 0x22 B a cfg+18. Falta: semántica de la estructura cfg y del comando; callee crc compute aún lowconf.
VERIFY 0x8F68 | app_rx_wait_sem_timeout_by_len_maybe -> app_rx_wait_sem_timeout_by_len_lowconf | confianza baja | Handler en tabla de comandos RX (0x7dc): espera semáforo con timeout 1000*campo13bit(pkt), ret 4/14 timeout, 36 OK. Falta: semántica del campo, del semáforo global y de app_map_id_to_state (lowconf).
VERIFY 0x91CC | app_rx_params_pkt_copy_post_event_maybe -> app_rx_params_pkt_copy_post_event_lowconf | confianza baja | Handler en tabla (0x8c8): lee 0x1E B, copia 0x14 B a global, Event_post(128). Falta: significado de los parámetros y del evento 128; callee app_params_update_post_sem lowconf.
VERIFY 0x9A28 | lz_decompress_flagbits_v2_maybe -> lz_decompress_flagbits | confianza media | Descompresor LZ(src,dst): byte de flags (LSB=1 literal, 0 match); match de 3 bytes: offset 12 bits, len=(nib&0xF)+3, extensión varint si nib==0xF; fin con offset 4095. Algoritmo verificado en el pseudocódigo; formato exacto (¿variante conocida?) sin identificar.
VERIFY 0x9C90 | app_cfg_pkt_store17b_validate_crc_maybe -> app_cfg_pkt_store17b_validate_crc_lowconf | confianza baja | Handler en tabla (0x8d8): lee 20 B, tipo 3 + CRC16, copia 17 B a cfg+35. Falta: semántica de la estructura cfg y del comando.
VERIFY 0xA35C | ti_sysbios_heaps_HeapMem_Module_startup_maybe -> ti_sysbios_heaps_HeapMem_Module_startup__E | confianza alta | Module startup de HeapMem generado por XDC: recorre las instancias estáticas (Object__get__S), alinea buf, calcula size alineado a minBlockAlign. Está en la tabla de module startup (0xa80) junto a Hwi_initNVIC__E.
VERIFY 0xa5e4 | app_rx_slots_release_pkt_handle_maybe -> app_rx_slots_release_pkt_handle_lowconf | confianza baja | Handler de tabla (0x8c0): lee 5B, libera slots por máscara, Event_post(128). Falta: significado de 'slots'/estado y protocolo del comando.
VERIFY 0xaae4 | app_rx_cfg21_pkt_store_crc_maybe -> app_rx_cfg21_pkt_store_crc_lowconf | confianza baja | Handler de tabla (0x8cc): copia 0x15B a buffer global, CRC16 y recarga bloque. Falta: qué config es (bloque 21) y el comando.
VERIFY 0xbcc4 | app_rx_wait_sem_timeout_from_pkt_maybe -> app_rx_wait_sem_timeout_from_pkt_lowconf | confianza baja | Handler de tabla (0x7e8): timeout=len*1000 en Semaphore_pend, ret 36/31. Falta: semántica de los códigos de retorno.
VERIFY 0xcde4 | app_evt32_post_cmd13_ret17_maybe -> app_evt32_post_cmd13_ret17_lowconf | confianza baja | Handler de tabla (0x800): guarda byte, global=13, Event_post(32), ret 17. Falta: significado de cmd 13.
VERIFY 0xd7e4 | app_call_optional_hook_if_flag_maybe -> app_call_optional_hook_if_flag_lowconf | confianza baja | Llama hook opcional si flag. Referenciado solo desde tabla (0xae0). Falta: qué hook/flag.
VERIFY 0xd988 | app_boot_thread_type_main_if_flag_maybe -> app_boot_thread_type_main_if_flag_lowconf | confianza baja | Si ctx+12==0x10000 -> BIOS_setThreadType(Main). Falta: qué es ctx y el contexto de arranque.
VERIFY 0xda54 | app_image_header_pkt_handle_ret17_maybe -> app_image_header_pkt_handle_ret17_lowconf | confianza baja | Handler de tabla (0x7fc): delega en handler de cabecera de imagen, global=12, ret 17. Falta: semántica de cmd 12 / protocolo OAD.
VERIFY 0xdc72 | app_pkt_copy_payload_maybe -> app_pkt_copy_payload | confianza media | Copia payload (pkt+7) a dst con longitud u32 en pkt+3. Par con zero_payload en tabla (0xdd4/0xdd8). Comportamiento claro.
VERIFY 0xdd2c | app_pkt_zero_payload_maybe -> app_pkt_zero_payload | confianza media | Rellena a 0 dst con longitud u32 en pkt+3. Par con copy_payload. Comportamiento claro.
VERIFY 0xdd88 | app_ctx_clear_field4_byte16_maybe -> app_ctx_clear_field4_byte16_lowconf | confianza baja | Pone a 0 el byte +16 de *(ctx+4). Referenciado solo desde tabla (0x9b8). Falta: tipo de ctx.
VERIFY 0xdd98 | app_ctx_clear_ptr_field4_maybe -> app_ctx_clear_ptr_field4_lowconf | confianza baja | Limpia byte apuntado por ctx+4. Solo referenciada desde una tabla de punteros a funcion en 0x980 (junto a rutinas WDT/hal_timer). Falta: identificar el struct/slot de la tabla.
VERIFY 0xdcc8 | app_stub_ret0_d_maybe -> app_stub_ret0_d_lowconf | confianza baja | Stub que devuelve 0. Sin referencias localizadas. Falta: encontrar la tabla/callback donde se registra.
VERIFY 0xdcbc | app_stub_ret0_e_maybe -> app_stub_ret0_e_lowconf | confianza baja | Stub que devuelve 0. Sin referencias localizadas. Falta: encontrar la tabla/callback donde se registra.
VERIFY 0xd7fc | hal_rfc_pwr_nonbuf_enable_set_maybe -> hal_rfc_pwr_clk_enable_set | confianza media | Escribe 0x7FF (enable==1) o 0 en RFC_PWR_NONBUF_BASE(0x60040000)+0 = PWMCLKEN (habilita/deshabilita relojes del RF core); ret 0. Puntero en tabla RAM 0x20003ea4 junto a app_osc_switch_restart_clock_by_flag_lowconf y PowerCC26XX_standbyPolicy. Confianza media (offset 0 de PWMCLKEN inferido de driverlib).
VERIFY 0xd43c | sys_clock_tick_flag_dispatch_maybe -> sys_clock_tick_flag_dispatch_lowconf | confianza baja | Pone un flag a 1 y llama a un fxn indirecto de struct global; puntero en tabla RAM 0x20004480. Falta: identificar el struct y el rol del callback.
VERIFY 0x7f7c | ti_sysbios_knl_Clock_workFunc_maybe -> ti_sysbios_knl_Clock_workFunc | confianza alta | Coincide con Clock_workFunc de SYS/BIOS (modo dinamico): BASEPRI, TimerProxy_getCurrentTick, walkQueueDynamic, scheduleNextTick. Puntero en Swi (RAM 0x20004288).
VERIFY 0x288 | sys_thunk_c4_loop_until_zero_maybe -> sys_thunk_c4_loop_until_zero_lowconf | confianza baja | Bucle: llama al thunk off_C4 hasta que *global==0. Region de arranque/parche. Falta: saber que hace el thunk y el global.
VERIFY 0x178 | rf_patch_copy_mem_crc_flag_maybe -> rf_patch_copy_mem_crc_flag_lowconf | confianza baja | Llama a funcion indirecta (copia mem + CRC?) y actualiza flags en struct (+83). Region de parches; desensamblado dependiente de tablas de literales. Falta: identificar callee y struct.
VERIFY 0x154 | rf_patch_pop_fragment_call_maybe -> rf_patch_pop_fragment_call_lowconf | confianza baja | Sin decompilacion (Hex-Rays None). Falta: desensamblar a mano y resolver.
VERIFY 0x128 | boot_stub_post_call_adjust_field_maybe -> boot_stub_post_call_adjust_field_lowconf | confianza baja | Llama fn indirecta (off_264); si ret==2 y condiciones, ajusta u16 (+6). Hermana de 0xc8. Falta: identificar la fn indirecta y el struct.
VERIFY 0xEE | boot_stub_wrapper_flag_toggle_call_maybe -> boot_stub_wrapper_flag_toggle_call_lowconf | confianza baja | sin callers/xrefs; literales off_250/25C/260 sin resolver
VERIFY 0xC8 | rf_patch_cfg_block19_fixup_maybe -> rf_patch_cfg_block19_fixup_lowconf | confianza baja | sin callers; off_254 y campo ajustado sin confirmar
VERIFY 0x70 | sys_thunk_6c_loop_until_zero_maybe -> sys_thunk_6c_loop_until_zero_lowconf | confianza baja | sin callers; global off_80 y thunk off_6C sin identificar

## Fase B — vectores y cadena de arranque (2026-10-22)
0x0 | -> g_hwi_reset_vectors | confianza alta | Hwi_resetVectors TI-RTOS, 15 palabras (SP..PendSV); IRQs no estan aqui
0x20000000 | g_ui32TickIndex -> g_hwi_ram_vectors | confianza alta | tabla VTOR en RAM (volcado); etiquetas FLIRT internas (SendData, Flush, g_ui32Status...) son ruido
0x20002800 | -> g_hwi_dispatch_table | confianza alta | Hwi dispatchTable; objetos con intNum 0x10/0x14/0x19/0x1A/0x2C
0xB280 | reset_handler -> Reset_Handler | confianza alta | _c_int00 TI-RTOS
0xDD68 | boot_trim_setup_canary_check_lowconf -> xdc_runtime_Startup_reset__I | confianza alta | Boot_trimDevice + checkRevision
0xD8BC | crt_call_main_noreturn_alt_lowconf -> _args_main | confianza alta
0xC46E | app_main_init_and_start_bios -> main | confianza alta | sin ICall/BLE: app RF propietaria
0xB678 | initializeAndCallFunctions -> Watchdog_init | confianza alta | fxnTable idx3
0xB5B0 | initializeSystemBoot -> ADC_init | confianza alta | fxnTable idx4, 2 configs
0x5DE0 | app_task_prio1_entry_lowconf -> app_main_task_fxn | confianza media | Task prio1 stack 5120
0xDC8E | nullsub_11 -> NMI_Handler | confianza alta | ram_vectors[2]
0xD5A4 | pin_hwi_gpio_evflags_clear_swi_or -> GPIO_IRQHandler | confianza alta | vec16
0xD43C | sys_clock_tick_flag_dispatch_lowconf -> AON_RTC_IRQHandler | confianza alta (vinculo) / media (semantica) | vec20
0x797C | rf_hwi_cpe0_resume_cmdq_lowconf -> RFC_CPE0_IRQHandler | confianza alta | vec25
0xA850 | hwiFxnHw (sin cambio, ancla SDK) | confianza alta | vec26 RFC_HW
0x266C | power_rcosc_calib_state_step_lowconf -> AUX_COMB_IRQHandler | confianza alta | vec44 = PowerCC26XX_auxISR
0xCF9C | hal_crypto_hwi_isr -> CRYPTO_IRQHandler | confianza media | vec39 previsto, no registrado en volcado
PENDIENTE: 0x77A8 hal_timer_open_start_oneshot_lowconf es WatchdogCC26XX_open (Hwi_plug NMI) -> revisar fxnTables WDT(off_974)/ADC(off_9A8) cuyos nombres no cuadran con el orden del SDK

## Fase B — tarea principal y camino RF (2026-10-22)
FIX noreturn | thunks FLASH j_ti_sysbios_knl_Task_sleep__E, Clock_setTimeout, Clock_walkQueueDynamic, Swi_construct, RtsGateProxy_enter, rtsLock/Unlock, *_destruct: prototipo explicito sin __noreturn (la ROM tenia Task_sleep etc. marcados noreturn por error; ROM NO tocada) | confianza alta
FIX fronteras | recreadas/extendidas: app_init_sequence 0x4D18-0x4E22, app_version_change_reset_wait_restart_clock, app_clock_restart_cfg_timeout, app_state_reset_defaults_and_post_events, app_clock_set_mode_timeout, app_rx_ctx_reset_start_clock30, sys_swi_construct(+wrapper), app_clock_restart_scaled_period/alt, app_clock_a/b_restart_with_scaled_timeout, app_clock_restart_with_timeout (0xD1AA), app_hw_init_thunk, app_pkt_validate_crc_restart_clock (0x89E8), ti_sysbios_BIOS_rtsLock (0xD41E); flag noreturn retirado | confianza alta
0x5DE0 | app_main_task_fxn -> app_main_task_fxn | confianza alta | Tarea principal (prio1, stack 5120). app_init_sequence y luego bucle: Event_pend(g_app_rtos.event, OR=all, forever); vfn slot0 (wdt?), app_cfg_periodic_save_check; despacho por bit: 0x8000 app_epd_show_selected_image(+contador; suprimido si byte_20004121==1), 0x800 app_rx_ctx_state_poll_loop+Sem_pend(sem_wake,0), 0x2 Task_sleep(100ms)+si DIO21==0 app_event_flags_dispatch(word_20002B19)+Sem_pend(sem_wake,0), 0x4 app_rf_adv_burst_or_sync_step, 0x10000 app_rf_set_chan0_then_sleep, 0x8 app_proto_run_from_event, 0x20 app_factory_reset_state, 0x40 app_nv_slot_prepare_and_load_cfg, 0x80 app_slot_poll_post_event_8000, 0x100 nullsub_7, 0x400 prepare_copy_flashmem, 0x2000 app_ota_image_verify_or_halt, 0x20000 app_cfg_save_with_crc. Bit 0x1000 se postea pero no se atiende. (Antes truncada por noreturn espurio de Task_sleep.)
0x4D18 | app_init_sequence_lowconf -> app_init_sequence | confianza alta | Init de la tarea principal: app_obj_create_and_init_via_vfn, FlashProtect 17 sectores, app_hw_init_thunk (sleep 500ms, PIN B, sleep 200ms, tabla de init off_E118), app_init_state_tables_and_pins, 3 Clocks auxiliares (100 ticks->mailbox {1,2}; A/B 1s), Clock de cfg, y los 5 Clocks de g_app_rtos: clk_wake_period=cfg[0xB] s (start, cb->EV 0x8), clk_proto_c=cfg[0xC] s, clk_proto_b=200ms, clk_proto_a=100ms (cb->EV 0x8, parados), clk_state=300*u16 ticks (start). Tick = 10us (g_clock_tick_period_us). Antes truncada por noreturn espurio.
0x675C | rf_init_rtos_objects -> app_rtos_objects_construct | confianza alta | Construye g_app_rtos: Mailbox(msgSize=5, numMsgs=20), 3 Semaphores (led, b, wake) y Event; NO son objetos del driver RF (el RF_Object esta en g_rf_object). El mailbox lo alimentan rf_rx_cb_post_mailbox {2,3} y el clock 100 ticks {1,2}.
0xADC | dword_ADC -> g_clock_tick_period_us | confianza alta | Clock_tickPeriod = 10 us (constante TI-RTOS en flash).
0x81D0 | app_state_advance_and_run_proto_lowconf -> app_proto_run_from_event | confianza media | Handler de EV 0x8 (clocks wake_period/proto_a/b/c): segun estado (7->8, 25->26, 28->29, otro->4) para el Clock correspondiente, avanza estado, acumula tiempo y ejecuta app_proto_state_machine.
0xD710 | app_counter_inc_event8_post_lowconf -> app_clk_cb_wake_period | confianza alta | Cb de g_app_rtos.clk_wake_period (periodo cfg[0xB] s): ++contador de despertares (dword_2000412C) y Event_post(EV 0x8 = run proto).
0xDC38 | app_event8_post_a_lowconf -> app_clk_cb_proto_a | confianza alta | Cb de g_app_rtos.clk_proto_a (100 ms): Event_post(EV 0x8 = run proto).
0xDBF8 | app_event8_post_b_lowconf -> app_clk_cb_proto_b | confianza alta | Cb de g_app_rtos.clk_proto_b (200 ms): Event_post(EV 0x8 = run proto).
0xDBE8 | app_event8_post_c_lowconf -> app_clk_cb_proto_c | confianza alta | Cb de g_app_rtos.clk_proto_c (cfg[0xC] s): Event_post(EV 0x8 = run proto).
0xD3B4 | app_event2_post_and_sem_post -> app_pin_cb_button_post_evt | confianza media | Callback PIN registrado en hal_pin_open_and_set_output_or_halt: Event_post(EV 0x2) + Semaphore_post(sem_wake). El handler comprueba DIO21 a nivel bajo tras 100 ms (pulsador con antirrebote).
0x7270 | rf_rx_cmd_post_wait_mailbox -> rf_rx_adv_wait_pkt | confianza alta | (sync_word, phy_mode, tx_dbm, freq_mhz, half_mhz, timeout_10us, len, out): rf_set_phy_mode_freq_txpower; CMD_PROP_RX_ADV con syncWord=bswap(sync_word) y maxLen=len (rf_rx_adv_post_timed); Mailbox_pend(timeout); si msg.code==3 (RxEntryDone) copia len B de la entrada de g_rf_rx_data_queue a out y ret 0; si no RF_cancel y ret 4. La sync word hace de direccion del nodo.
0x8DF4 | rf_cmd_setup_and_post -> rf_rx_adv_post_timed | confianza alta | Rellena g_rf_cmd_prop_rx_adv (pQueue, syncWord0, maxPktLen, endTrigger, endTime=RAT_now+40*timeout) y RF_postCmd(prio normal, cb rf_rx_cb_post_mailbox, mask RxEntryDone).
0x640C | rf_post_timed_cmd -> rf_rx_post_timed_by_mode | confianza alta | Igual que rf_rx_adv_post_timed pero segun phy_mode: 2/3 (BLE PHY) -> g_rf_cmd_prop_rx, si no g_rf_cmd_prop_rx_adv. Cb rf_rx_cb_post_mailbox. Caller: escaneo rf_rx_scan_collect_7b_entries.
0xA9F4 | rf_run_schedule_cmd_mode_params -> rf_tx_run_by_mode | confianza alta | TX sincrono: phy_mode 2/3 -> g_rf_cmd_prop_tx, si no g_rf_cmd_prop_tx_adv; fija syncWord/len/pPkt, RF_runScheduleCmd y para timers. Devuelve RF_EventMask.
0x8644 | rf_tx_pkt_with_crc16_lowconf -> rf_tx_scan_probe | confianza media | TX de sondeo en el escaneo (estados 32/34 de app_proto_state_machine): payload 4B (id del nodo, g_node_radio_ids+7) + CRC16-CCITT encadenado con 4B de cfg; sync = bswap(g_node_radio_ids+2); freq = 2400 + ch/2 MHz (+0.5 si ch impar); phy_mode y tx_dbm de g_rf_link_cfg. Se cuelga si el TX no termina (bit1).
0x200029E8 | word_200029E8 -> g_node_radio_ids | confianza media | Identidad radio del nodo: +2..+5 sync TX (bswap), +6.. sync RX, +7 id 4B usado en el sondeo. Cargado de config persistente.
0x20002BF4 | dword_20002BF4 -> g_rf_link_cfg | confianza media | Cfg de enlace: byte0 bits3-4 = phy_mode A, byte1 bits6-7 = phy_mode B, byte3 = canal (2400+ch/2 MHz).
0x20002A8D | byte_20002A8D -> g_rf_tx_dbm_cfg | confianza media | TX power (dBm, int8 signo-magnitud) por modo A/B para g_rf_tx_power_table.
0x1330 | app_proto_state_machine -> app_proto_state_machine | confianza media | Maquina de estados del protocolo RF (estado en ctx[3], siguiente ctx[4]); patron 'armar timeout (Mailbox drain + clock) -> RX con sync del nodo'. 3-6: RX 6B de sincronizacion/beacon + media recortada de 10 RSSI + despacho por tipo de cabecera (tabla off_18C0). 7-9: poll 2B (250) + comando sleep. 12-15: RX 26B datos/cfg con CRC. 16-21: RX bloques 26B cifrados AES-128 (16B) + CRC (descarga de imagen/datos). 22-24: construye y transmite respuesta 26B. 25-30: comandos 2B/6B (stop clock, sleep). 31-35: escaneo en phy_mode A y B: rf_reopen_by_phy_mode, rf_tx_scan_probe y recoleccion de respuestas 7B (400ms), dedup y guarda cfg. 36: fin (rearma clocks, flush NV). Llamada desde app_proto_run_from_event (EV 0x8).
0x200028C8 | off_200028C8 -> g_clk_proto_timeout | confianza alta | Clock_Handle del timeout de protocolo (one-shot). Cb app_clk_cb_proto_timeout_mbox -> Mailbox {src=1, code=2}.
0xD0E0 | app_clock_create_100ticks_lowconf -> app_clock_create_proto_timeout | confianza alta | Clock_create(cb=app_clk_cb_proto_timeout_mbox, 100 ticks=1 ms) -> g_clk_proto_timeout. Rearmado por app_clock_restart_with_timeout en cada estado 'armar timeout' de app_proto_state_machine.
0xD334 | app_clock_cb_mailbox_post_cmd1_sub2_lowconf -> app_clk_cb_proto_timeout_mbox | confianza alta | Cb de g_clk_proto_timeout: Mailbox_post(g_app_rtos.mbox, {src=1, code=2}, forever) = evento de timeout para la maquina de protocolo (frente a {2,3}=RX done del RF).
0xD194 | app_clock_restart_with_timeout -> app_clock_restart_with_timeout | confianza alta | Clock_stop + setTimeout(timeout) + start sobre g_clk_proto_timeout. (Antes truncada en 0xd1aa por noreturn espurio de los thunks SYS/BIOS.)
0xBAA8 | app_hw_init_run_fn_table_lowconf -> app_hw_init_run_fn_table | confianza alta | Task_sleep(500 ms), abre PIN set B, Task_sleep(200 ms) y ejecuta funciones de la tabla off_E118 indexadas por la lista de bytes byte_E0F8 (terminada en 0xFF). Antes marcada noreturn por error.
0x60A4 | app_event_flags_dispatch_lowconf -> app_event_flags_dispatch_lowconf | confianza baja | Llamada desde app_main_task_fxn al pulsar el boton (EV 0x2 + DIO21 bajo) con el bitmask word_20002B19: bit2 LED+sleep 3s, bit0 tx cfg pkt, bit3 stop clock+Event_post 8, bit1 sanitize params+Semaphore_post, nibble alto set params+Event_post 0x80. Falta: origen de word_20002B19.
0x75C | dword_75C -> g_rf_tx_power_table | confianza alta | tabla 37x3 {int8 dBm, u16 txPower}
0x5A18 | rf_post_cmd_mode_setup_chan_lookup_lowconf -> rf_set_phy_mode_freq_txpower | confianza alta | CMD_FS + ajuste setup por modo 0..3 + txPower de tabla
0xBA64 | pCb -> rf_rx_cb_post_mailbox | confianza alta | cb RF RxEntryDone -> Mailbox {2,3}
0xDEB0 | util_get_field_0x10_lowconf -> util_mailbox_num_free_msgs | confianza media
0xCD44 | app_state_init_from_default_copy_lowconf -> rf_patch_cpe_genfsk | confianza media | cpePatchFxn de g_rf_mode_prop
0xDE94 | j_app_state_init_from_default_copy_lowconf -> j_rf_patch_cpe_genfsk | confianza media
0xC5CC | rf_ram_cfg_copy_init_lowconf -> rf_patch_cpe_bt5 | confianza media | cpePatchFxn de g_rf_mode_ble5
0xDE90 | j_rf_ram_cfg_copy_init_lowconf -> j_rf_patch_cpe_bt5 | confianza media
0x9658 | app_rf_open_radio_cfg_a -> rf_open_prop_fsk | confianza alta
0x87E0 | app_rf_open_radio_cfg_b -> rf_open_ble5_phy | confianza alta
0xD530 | app_rf_reopen_by_mode -> rf_reopen_by_phy_mode | confianza alta
0xDD44 | app_rf_rx_queue_init_and_open_cfg_a_lowconf -> rf_init_rx_queue_and_open | confianza alta
0x20004374 | dword_20004374 -> g_rf_cmd_prop_radio_setup (rfc_CMD_PROP_RADIO_SETUP_t) | confianza alta | 2-FSK dev 186kHz, sync 32b
0x2000430C | dword_2000430C -> g_rf_cmd_ble5_radio_setup (cmd 0x1820, tipado rfc_radioOp_t: falta tipo BLE5 en til) | confianza alta
0x20004448 | pOp -> g_rf_cmd_fs (rfc_CMD_FS_t) | confianza alta | 2487 MHz en volcado
0x20004460 | stru_20004460 -> g_rf_cmd_prop_tx | confianza alta
0x20004330 | dword_20004330 -> g_rf_cmd_prop_rx | confianza alta
0x200041F0 | dword_200041F0 -> g_rf_cmd_prop_rx_adv | confianza alta
0x20004394 | stru_20004394 -> g_rf_cmd_prop_tx_adv | confianza alta
0x200044B8 | dword_200044B8 -> g_rf_mode_prop (RF_Mode) | confianza alta
0x200044A8 | dword_200044A8 -> g_rf_mode_ble5 (RF_Mode) | confianza alta
0x20002708 | off_20002708 -> g_rf_handle (RF_Handle) | confianza alta
0x20002738 | -> g_rf_object (RF_Object) | confianza alta
0x20002BDC | queue -> g_rf_rx_data_queue (dataQueue_t) | confianza alta
0x20000208 | dword_20000208 -> g_app_rtos (struct app_rtos_t) | confianza alta
0xDF28 | j_ti_sysbios_knl_Event_pend__E: prototipo SDK aplicado | confianza alta
PENDIENTE: bit EV 0x1000 (app_clock_cb_state_event_post_or_stop) sin handler; EV 0x40 sin poster con constante; tipo rfc_CMD_BLE5_RADIO_SETUP_t no esta en el til; estados de app_proto_state_machine y tabla off_18C0 por detallar; codigo huerfano en 0x5EE0-0x5FB2, 0x7490-0x751A, 0x1EB0A-0x1EB60 sin revisar

## Fase B — maquina de estados app_proto_state_machine (2026-10-23)
NOTA: off_18C0 era un literal-pool; la tabla real de despacho esta en 0x7CC (g_proto_handler_table, 19 entradas) indexada por g_proto_ctx.handler_idx. Fronteras rehechas: 0x747C (codigo huerfano 0x7490-0x751A -> funcion), 0xB00C y 0xC6EC (empezaban 2B tarde).
0x3CAC | app_rx_pkt_store_chunk20b_to_nv_lowconf -> app_cmd_h40_data_chunk_store | Handler sesion tipo 0x40/sub 11 (idx11): bloque de 20B con indice 14b (<=6000) en bitmap; acumula en RAM 0x1800B o NV; resp_cmd=11; Event_post 0x40 (consume app_nv_slot_prepare_and_load_cfg_lowconf) o 0x20 (reset de estado) si la region flash esta sucia (status 6). Ret 17. ORIGEN DEL EVENTO 0x40. Confianza: media
0x4F84 | rf_rx_scan_collect_7b_entries_lowconf -> rf_rx_scan_collect_7b_entries | Escaneo (estados 32/34): RX temporizado (len 6, sync=bswap(g_node_radio_ids+1), canal g_rf_link_cfg[3]) y por cada RxEntryDone guarda 7B (6B payload + RSSI) en g_scan_entries (GPRAM 0x11000000, 800 entradas, indice g_scan_entry_idx, contador g_scan_rx_count). Ret 6 si vence la ventana a3 sin mensajes (el caller re-sondea), 4 al llegar otro mensaje (p.ej. timeout de g_clk_proto_timeout {1,2}) = fin del escaneo. Confianza: alta
0x5818 | app_image_header_handle_pkt_lowconf -> app_cmd_h20_image_block_store | Handler idx16 (bloques de imagen tipo 0x20, ya descifrados): si cambia la version (pkt[0]&0x1F) borra region app; indice 14b<=6000 en bitmap, escribe 20B en flash 0xF000+20*(idx-1); al completar Event_post 0x2000 (OTA CRC16+MD5). resp_cmd=16. Ret 20 (seguir en bucle de bloques). Confianza: media
0x682C | rf_rx_cmd_6b_masked_addr_to_buf_lowconf -> rf_rx_beacon_6b | RX 6B (estado 5): sync = id de grupo (g_node_radio_ids+6 con byte2=0), PHY 1, canal +0x12, timeout 400 ticks (4 ms). Copia 7B (incluye RSSI en [6]). Ret 0 ok / 4 timeout. Confianza: alta
0x69B8 | app_rf_rx_cfg_pkt_apply_and_run_lowconf -> rf_tx_response_26b_power_ramp | Estado 24: TX 26B (CMD_PROP_TX_ADV sync=bswap(g_node_radio_ids+2), canal de sesion). Si pkt[5] (seq) y 18B de payload repiten la anterior, sube el indice de potencia TX (tope cfg+4) = reintento con mas potencia; si el TX falla RF_close + reabre. Ret 0. Confianza: media
0x6CB4 | app_rx_pkt_cmd_handle_lowconf -> app_bcn_h20_slot_cmd | Handler beacon tipo 0x20 (idx0, tabla g_proto_handler_table): beacon de grupo con mascara de slots (bit id%24); 0xE1 -> token AES/CRC; 0x1E/0x2D -> cfg con CRC; si el bit de este nodo esta activo -> app_cmd_dispatch_by_id. Ret 36 (fin). Confianza: media
0x6D70 | app_rx_cmd_wait_slot_sem_short_lowconf -> app_bcn_h40_wake_poll_delayed | Handler beacon tipo 0x40 (idx1): si bit de slot del nodo: espera t*10ms (t=13b de pkt[0..1]) en sem_wake; timeout y t<=800 -> fija canal/timeout de sesion (pkt[5] nibbles) y wake_mode=7 (poll) -> ret 7; timeout y t>800 -> ret 4 (re-escuchar beacon); sem posteado (interrumpido) -> wake_mode 3 -> ret 3. Sin bit -> 36. Confianza: media
0x6F9C | app_rx_cmd_wait_slot_sem_long_lowconf -> app_bcn_h60_poll_now | Handler beacon tipo 0x60 (idx2): si bit de slot: fija canal/timeout de sesion (nibbles pkt[5]) y espera t*10ms en sem_wake; timeout -> ret 8 (poll 2B inmediato); interrumpido -> wake_mode 3, ret 36. Sin bit -> 36. Confianza: media
0x7108 | app_pkt26_params_handle_lowconf -> app_cmd_h80_params | Handler sesion tipo 0x80 (idx17, sin cifrar): resp_cmd=17; valida 2B de id, actualiza parametros y Event_post 0x80; status 1/2 si error. Ret 17. Confianza: media
0x7320 | app_version_change_reset_wait_restart_clock_lowconf -> app_ota_wake_prepare_and_wait | Si cambia version OTA (hdr[1], hdr[6]) borra region app (0xF000-0x1CFFF) y resetea tablas; duerme hasta hdr[2..3] s desde la recepcion; rearma timeout 500*X+3000; ret 19 (-> estado 20 bloques de imagen). Confianza: media
0x747C | sub_747C -> app_bcn_h00_set_timing_cfg | Handler beacon tipo 0x00 (idx6): CRC16-CCITT(pkt[0..3] + 4B id de nodo con byte2=0) == pkt[4..5]; segun pkt[0]&0xF (1/2/3) actualiza cfg +2/+3/+4 (word_20002A78), limita a <6 y guarda cfg con CRC. Ret 36. Confianza: media
0x78E0 | app_rx_slot_match_mask_update_lowconf -> app_cmd_h40_slot_match | Handler sesion tipo 0x40/sub 14 (idx14): resp_cmd=14; compara 8 ids de 2B con tabla de slots (stride 10), actualiza mascara; status 5/14/25. Ret 17. Confianza: baja-media
0x7AB4 | app_cfg_blob_validate_and_scan_lowconf -> app_ota_wake_validate_match_node | Estado 15: guarda cabecera 8B en g_ota_wake_hdr; CRC 26B mal -> ret 15 (reintentar); para timeout; si hdr[6]==25 o hdr[0]>=5 -> 36; recorre hdr[7] ids de 4B: si alguno es este nodo -> app_ota_wake_prepare_and_wait (ret 19); si no 36. Confianza: media
0x7C84 | app_rx_pkt_state_transition_lowconf -> app_cmd_h60_query_resp | Handler sesion tipo 0x60 (idx15): si status>150 -> resp_cmd=20, ret 22; si tipo coincide con resp_cmd guarda cabecera y ret 22 (construir respuesta) para resp_cmd 9..12/17 o 13/14 si el id coincide; si no reset y ret 17. Confianza: media
0x8974 | app_pkt_validate_crc_restart_clock_lowconf -> app_session_open_validate | Estado 13: exige tipo 0xC0 y CRC 26B (si no ret 13 = reintentar RX); para timeout; si el bit de este nodo (id%160) esta en la mascara pkt[2..]: g_proto_session_chan=pkt[1], rearma timeout -> ret 16 (sesion abierta); si no -> app_proto_fallback_state. Confianza: alta
0x8F68 | app_rx_wait_sem_timeout_by_len_lowconf -> app_bcn_hC0_ota_wake_wait | Handler beacon tipo 0xC0 (idx4): canal de sesion de pkt[5]; espera t*10ms en sem_wake; timeout -> ret 14 (RX 26B wake OTA en dir de grupo) o 4 si t>800; interrumpido -> wake_mode 3, ret 36. Confianza: media
0x9334 | app_pkt_build_by_state_26b -> app_resp_build_26b_by_cmd | Estado 22: construye respuesta 26B segun g_proto_resp_cmd (9 ack, 10 hdr_crc, 11-12 bitmap, 13 cfg, 14 8 words, 17 status, 20 hdr_crc16 -> resp_cmd 21). Ret 24 (TX) / 17 fallo bitmap / 16 cmd invalido. Confianza: media
0xAE44 | rf_rx_cmd_26b_to_buf -> rf_rx_session_pkt_26b | RX 26B (estado 17): sync = g_node_radio_ids+7, canal g_proto_session_chan, timeout 1 s * g_proto_session_timeout_s. Ret 0/4. Confianza: alta
0xB00C | sub_B00C -> app_cmd_h00_cfg11_set_chan0 | Handler sesion tipo 0x00 (idx9): resp_cmd=9; copia 11B; si pkt[3]==4 copia 22B y Event_post 0x10000 (set chan0+sleep). Ret 17. Confianza: media (frontera rehecha: antes empezaba en 0xB00E)
0xB12A | app_hdr_type_bits_to_index -> app_bcn_type_to_handler_idx | Beacon: bits 7:5 de pkt[0] -> indice de g_proto_handler_table: 0x00->6, 0x20->0, 0x40->1, 0x60->2, 0x80->3, 0xA0->7, 0xC0->4, 0xE0->5. Escribe g_proto_ctx.handler_idx. Confianza: alta
0xB420 | app_rf_rx_cmd_26b -> rf_rx_image_block_26b | RX 26B (estado 20): sync de grupo (+6, byte2=0), canal +0x12, timeout 1 s * g_proto_session_timeout_s. Ret 0/4. Confianza: alta
0xB7B8 | app_cmd_type_to_code_lowconf -> app_cmd_type_to_handler_idx | Paquete de sesion 26B: bits 7:5 de pkt[0] -> indice de g_proto_handler_table: 0x00->9, 0x20->12, 0x40->app_cmd40_subtype_to_handler_idx (11/13/14), 0x60->15, 0x80->17, 0xA0->10, resto->18. Confianza: alta
0xBB20 | app_cmd_sleep_ms_a0_hdr_lowconf -> app_poll_resp_sleep_or_open | Estado 9: respuesta de poll 2B. Tipo 0xA0: para clock y duerme (n-2)*10ms (n=13b) -> ret 12 (abrir sesion); otro -> ret 9 (repetir poll). Confianza: alta
0xBB98 | app_cmd_parse_hdr_validate_lowconf -> app_cmd40_subtype_to_handler_idx | Tipo 0x40: guarda pkt[0]&0x1F y pkt[3]&0xF; mascara coincide -> 13; check_pointer_value -> 14; si no 11 (bloque de datos). Confianza: media
0xBBD4 | rf_rx_cmd_26b_masked_addr_fixed_timeout_lowconf -> rf_rx_ota_wake_26b | RX 26B (estado 15): sync de grupo (+6, byte2=0), canal +0x12, timeout 1 s. Ret 0/4. Confianza: alta
0xBC10 | rf_rx_cmd_6b_masked_addr_lowconf -> rf_rx_bcn_search_6b | RX 6B (estado 30): sync de grupo (+6, byte2=0), canal +0x12, timeout 4 ms. Ret 0/4. Confianza: alta
0xBC88 | app_clock_stop_by_state_lowconf -> app_proto_clock_stop_by_wake_mode | Clock_stop del Clock asociado a g_proto_wake_mode: 7 clk_proto_c, 25 clk_proto_b, 28 clk_proto_a, otro clk_wake_period. Confianza: alta
0xBCC4 | app_rx_wait_sem_timeout_from_pkt_lowconf -> app_bcn_hA0_scan_wait | Handler beacon tipo 0xA0 (idx7): copia beacon a g_rf_link_cfg (phy A/B, canal); espera t*10ms (14b) en sem_wake; timeout -> ret 31 (escaneo dual-PHY); interrumpido -> 36. Confianza: media
0xBF3C | app_cmd_stop_clock_sleep_lowconf -> app_alt_poll_resp_sleep_or_open | Estado 27: respuesta 2B en dir alternativa. Tipo 0xA0: para clock, duerme n*10ms -> ret 12; si no ret 27. Confianza: alta
0xBFAC | rf_rx_cmd_26b_cached_addr_timeout100000 -> rf_rx_session_open_26b | RX 26B (estado 13): sync unicast (+6), canal +0x13, timeout 1 s. Ret 0/4. Confianza: alta
0xBFE4 | rf_rx_cmd_2b_cached_addr_timeout400 -> rf_rx_alt_poll_2b | RX 2B (estado 27): sync alternativa (g_node_radio_ids+0xE), canal +0x14, timeout 4 ms. Ret 0/4. Confianza: alta
0xC054 | app_clock_start_by_state_lowconf -> app_proto_clock_start_by_wake_mode | Clock_start del Clock asociado a g_proto_wake_mode (28 clk_proto_a, 25 clk_proto_b, 7 clk_proto_c, otro clk_wake_period); estado 36 de app_proto_state_machine. Confianza: alta
0xC190 | app_err_code_select_lowconf -> app_proto_set_aes_err_status | Si g_aes_key_sel (0x20004014) == 0x11: g_proto_status = 152 (arg 2/4) o 151. Confianza: media
0xC364 | rf_rx_cmd_2b_cached_addr_timeout250 -> rf_rx_poll_2b | RX 2B (estado 9): sync unicast (g_node_radio_ids+6), canal +0x13, timeout 250 ticks (2.5 ms). Ret 0/4. Confianza: alta
0xC408 | app_state_reset_check_default_lowconf -> app_proto_fallback_state_reset | Destino de j_ (idx18, tipo de sesion desconocido 0xC0/0xE0): flag=0; wake_mode 28 -> 28; base 7 -> wake_mode 7, ret 7; si no wake_mode=3, ret 3. Confianza: media
0xC6EC | sub_C6EC -> app_cmd_hA0_msg26_post_ev400 | Handler sesion tipo 0xA0 (idx10): resp_cmd=10; copia 26B a buffer y Event_post 0x400 (prepare_copy_flashmem). Ret 17. Confianza: media (frontera rehecha: antes empezaba en 0xC6EE)
0xC78C | app_map_id_to_state_lowconf -> app_proto_set_wake_mode | Fija g_proto_wake_mode (7/25/28, resto 3); para 3 y 7 tambien g_proto_base_wake_mode. El modo elige el Clock que despierta (EV 0x8): 3 clk_wake_period, 7 clk_proto_c, 25 clk_proto_b, 28 clk_proto_a. Confianza: alta
0xCC02 | app_cmd_task_sleep_ret30 -> app_bcn_search_resp_sleep_or_open | Estado 30: beacon 6B en busqueda. Tipo 0x40: duerme n*10ms -> ret 12; si no ret 30. Confianza: alta
0xCDE4 | app_evt32_post_cmd13_ret17_lowconf -> app_cmd_h40_post_ev20 | Handler sesion tipo 0x40/sub 13 (idx13): guarda pkt[5], resp_cmd=13, Event_post 0x20 (app_factory_reset_state). Ret 17. Confianza: media
0xCEAC | app_status_code_select_lowconf -> app_proto_fallback_state | flag=0; devuelve wake_mode 28 -> 28, base 7 -> 7, si no 3 (= dormir hasta el siguiente despertar). Confianza: alta
0xD394 | app_map_state_by_byte7_lowconf -> app_proto_wake_mode_restore_base | Vuelve al modo base: base==7 -> wake_mode 7, ret 8; si no wake_mode 3, ret 4. Confianza: alta
0xDA40 | app_state_reset_unless_11_lowconf -> app_proto_state_reset_unless_data_xfer | Si resp_cmd != 11 (transferencia de datos en curso) -> app_state_reset_lowconf. Confianza: media
0xDA54 | app_image_header_pkt_handle_ret17_lowconf -> app_cmd_h20_image_block_first | Handler sesion tipo 0x20 (idx12): primer bloque de imagen (descifrado AES) -> app_cmd_h20_image_block_store; resp_cmd=12. Ret 17. Confianza: media
0xDB0C | util_set_byte_16_or_18_by_hdr_lowconf -> app_image_blk_type_to_handler_idx | Estado 20: tipo 0x20 -> handler 16 (app_cmd_h20_image_block_store); si no 18. Confianza: alta
0xDE9C | app_stub_ret36_c_lowconf -> app_proto_h_invalid | Handler idx8 (tipo de beacon invalido): ret 36. Confianza: alta
0xDEA0 | app_stub_ret36_b_lowconf -> app_bcn_h80_nop | Handler beacon tipo 0x80 (idx3): sin accion, ret 36. Confianza: alta
0xDEA4 | app_stub_ret36_a_lowconf -> app_bcn_hE0_nop | Handler beacon tipo 0xE0 (idx5): sin accion, ret 36. Confianza: alta
0x7CC | off_7CC -> g_proto_handler_table | Tabla de 19 handlers int(*)(uint8_t *pkt) indexada por g_proto_ctx.handler_idx; devuelven el siguiente estado. 0-8 beacon 6B (app_bcn_type_to_handler_idx), 9-18 sesion 26B (app_cmd_type_to_handler_idx), 16 bloques de imagen. Confianza: alta
0x20002A80 | byte_20002A80 -> g_proto_poll_retry_max | Maximo de polls 2B sin respuesta antes de volver a beacon (cfg+8). Confianza: media
0x20002A81 | byte_20002A81 -> g_proto_base_wake_mode | Modo base al que se vuelve (3 o 7). Confianza: alta
0x20002A82 | byte_20002A82 -> g_proto_wake_mode | Modo de escucha que elige el Clock de despertar (EV 0x8): 3 beacon (clk_wake_period), 7 poll (clk_proto_c), 25 poll alternativo (clk_proto_b, boton), 28 busqueda de beacon (clk_proto_a, countdown). Confianza: alta
0x20002A87 | byte_20002A87 -> g_proto_session_timeout_s | Timeout de RX de sesion en segundos (multiplica 1 s). Confianza: media
0x20002B1F | byte_20002B1F -> g_rssi_last | Ultimo RSSI (|dBm|) de beacon. Confianza: alta
0x20002B5C | dword_20002B5C -> g_tx_last_payload | Ultimos 18B de payload TX (detecta retransmision). Confianza: media
0x20002BB3 | byte_20002BB3 -> g_rssi_hist | Historico de 10 RSSI (|dBm|) de beacons; media recortada en app_trimmed_mean10_apply_offsets. Confianza: alta
0x20002BFC | dword_20002BFC -> g_ota_wake_hdr | Cabecera 8B del paquete de despertar OTA (estado 15): [0]<5, [1] version, [2..3] retardo s, [6] version2 (25=ignorar), [7] n de ids de 4B. Confianza: media
0x20002C0B | byte_20002C0B -> g_proto_ctx | Contexto de app_proto_state_machine (proto_ctx_t): handler_idx, last_handler_idx, prev_state, state, next_state. Confianza: alta
0x20002C1E | byte_20002C1E -> g_tx_last_seq | Seq (pkt[5]) de la ultima respuesta TX. Confianza: media
0x20004014 | byte_20004014 -> g_aes_key_sel | Seleccion de modo/clave AES (nibble bajo=habilitado/modo, alto=clave). Confianza: media
0x20004100 | byte_20004100 -> g_proto_poll_retry_cnt | Contador de polls 2B (estado 9). Confianza: alta
0x20004101 | byte_20004101 -> g_proto_alt_poll_cnt | Contador de polls 2B alternativos (estado 27, max 10). Confianza: alta
0x20004102 | word_20004102 -> g_proto_bcn_search_cnt | Contador de intentos de busqueda de beacon (estado 30, max 300). Confianza: alta
0x20004104 | byte_20004104 -> g_proto_session_chan | Canal RF de la sesion unicast (de beacon pkt[5] o del 0xC0 pkt[1]). Confianza: alta
0x20004105 | byte_20004105 -> g_proto_resp_cmd | Comando de sesion en curso / selector del constructor de respuesta 26B (9..17, 20/21). Confianza: media
0x20004106 | byte_20004106 -> g_proto_bcn_search_abort | Flag para abortar la busqueda de beacon (estado 30). Confianza: media
0x20004107 | byte_20004107 -> g_scan_done | 1 tras completar el escaneo dual-PHY (estado 35). Confianza: media
0x20004108 | byte_20004108 -> g_tx_power_ramp_idx | Escalon de potencia TX de la respuesta; sube en cada retransmision identica. Confianza: media
0x2000410C | byte_2000410C -> g_proto_status | Codigo de estado que viaja en la respuesta (102 fallo AES, 151/152 modo/clave, 1/2/5/6/14/19/25...). >150 fuerza resp_cmd 20. Confianza: media
0x20004113 | byte_20004113 -> g_flash_app_region_dirty | 1 = region app de flash borrada por cambio de version (OTA/datos). Confianza: media
0x2000413C | byte_2000413C -> g_rssi_hist_idx | Indice del historico circular de 10 RSSI de beacon. Confianza: alta
0x2000413E | word_2000413E -> g_scan_entry_idx | Indice u16 de escritura en g_scan_entries (reset en estado 32). Confianza: alta
0x20004140 | byte_20004140 -> g_scan_rx_count | Contador de respuestas recibidas en el escaneo (reset en estado 34). Confianza: alta
0x20002C0B | tipo proto_ctx_t {handler_idx,last_handler_idx,prev_state,state,next_state} aplicado; app_proto_state_machine(struct proto_ctx_t *ctx) | confianza alta
0x1330 | app_proto_state_machine: comentario reescrito con la tabla de estados completa | confianza alta
EV 0x40: origen = app_cmd_h40_data_chunk_store (0x3DD8, tras guardar bloque de 20B de datos tipo 0x40); consumidor = app_nv_slot_prepare_and_load_cfg_lowconf (bucle principal, LSRS #7). Mismo handler postea 0x20 si g_flash_app_region_dirty. | confianza alta
PENDIENTE: semantica de resp_cmd 10/13/14 y status codes; EV 0x1000 sin handler; codigo huerfano 0x5EE0-0x5FB2, 0x1EB0A-0x1EB60; estados 0-2/10/11/23 inalcanzables (default->1 bucle).
RESOLVE 0xC7BC | app_sched_disable_enter_lowconf -> app_sched_disable_enter_hard | confianza hard | Swi_disable+Task_disable+setThreadType(Main)+escritura de 'val' en globales; 40 callers todos en ROM BLE (0x1000xxxx), ninguno en app; requiere mapa/desensamblado de la ROM BLE para confirmar semantica de critical-section y pareja de salida
RESOLVE 0xAD14 | hal_ssi1_xfer_byte_drain_rx_lowconf -> hal_ssi1_write_byte_flush_rx | confianza media | tx de 1 byte por SSI1_DR, drena RX, espera BSY=0 (abort por byte_20004143), lee y descarta 1 byte; 12 callers hal_ssi1_cmd_*; periferico concreto sin confirmar
RESOLVE 0xCE5C | app_led_set_three_on_lowconf -> app_led_set_three_on | confianza media | led0_switch(pin 0,1,14 -> 1); usado por led task loop, erase-sector indicator y apply_mask; polaridad fisica asumida activo-alto
RESOLVE 0xBE5C | app_nv_slots_flush_pending_lowconf -> app_nv_slots_flush_pending | confianza media | recorre mascara de slots NV de imagen pendientes (dword_20003FB8), app_nv_slot_clear(i) y limpia bit; 10 callers (FSM, image store, release_unmasked); callee app_nv_slot_clear sigue lowconf
RESOLVE 0xD49A | hal_ssi1_cmd80_write_buf_lowconf -> hal_ssi1_cmd80_write_buf | confianza media | DIO4 low (CS), opcode 0x80, hal_ssi1_write_buf(ptr,len), DIO4 high; callers rx_ctx_state_poll_loop y radio_tx_load_start_wait; chip SSI1 y semantica de 0x80 sin confirmar

RESOLVE 0x9D58 | nv_file_write_lowconf -> nv_file_write | confianza media | Escribe (handle,off,src,len) en flash por trozos de 4K; callback 0xC74C hace Task_disable + ProgramFlash. Callers: nv_image_slot_*, app_img_chunked_rx_store_to_nv. Los nombres gfx_* de sus callees (get_graphics_buffer etc.) son engañosos: son tabla de ficheros NV, renombrar aparte.
RESOLVE 0xDCF0 | app_state_byte_get_lowconf -> Power_getDependencyCount | confianza media | Devuelve refcount[id] de dependencias de Power (base 0x20003DA0+0xEF). Usado en power_sleep (ids 0x11,0x10,0xF,0xB,0xA) para decidir dominios a apagar: patron Power_sleep del SDK.
RESOLVE 0xDAA4 | app_flag2_set_bit_lowconf -> app_nv_slot_used_mask_set_bit | confianza media | Activa bit en mascara 0x20003FB8 = slot NV de imagen ocupado/asignado (se llama tras util_bitmask_find_free_slot); app_nv_slots_flush_pending la limpia junto con la de pendientes 0x20003FBC.
RESOLVE 0xD614 | app_state_reset_lowconf -> app_proto_resp_reset | confianza media | Limpia payload de respuesta (8 B en 0x20002BEC) y g_proto_resp_cmd (0x20004105)=0x15 (valor por defecto/ninguna). Callers: factory reset, h60 query_resp, reset de estado proto.
RESOLVE 0xCFE4 | hal_ssi1_cmd_write_reg_lowconf -> hal_ssi1_ext_write_reg | confianza media | Transaccion SSI1 con CS=DIO4: baja CS, envia (a&0xF) y b, sube CS. Periferico SPI externo concreto no identificado (callers: rx ctx poll loop, tx load/start).
RESOLVE 0xC43C | hal_ssi1_cmd_read_bytes_lowconf -> hal_ssi1_ext_read_reg_bytes | confianza media | Transaccion SSI1 con CS=DIO4: envia 0x60|(addr>>8&3) y addr&0xFF, lee len bytes a buf, sube CS. Periferico externo no identificado (callers: rx ctx poll loop, rx_pkt_cmd_dispatch_aes_auth).
RESOLVE 0xA190 | power_op_dispatch_by_sel_lowconf -> power_op_dispatch_by_sel | confianza media | Dispatcher por selector: 1=construye Clock+Hwi(44), 2=crypto try-acquire power, 3=rcosc calibrate FSM. Nombre descriptivo; semantica fina de selectores por callers (clocks_power_init, hf_osc_cal).
RESOLVE 0x3B1C | power_rcosc_calibrate_state_machine_lowconf -> power_rcosc_calibrate_fsm | confianza media | FSM de 12 estados (byte struct+0xE4) estilo PowerCC26XX_calibrate: AUX WUC, DDI, Clock_start, Power_releaseDependency(14)/Constraint(2). Llamada desde AUX_COMB_IRQHandler. No confirmado LF vs HF.
RESOLVE 0xDB58 | app_struct_init_default_lowconf -> HwiP_Params_init | confianza media | Init {arg=0, priority=-1, enableInt=1}: Params de HwiP, usados antes de construir Hwi en rf_open_instance, pin_init, watchdog open, crypto open.
RESOLVE 0xD874 | hal_flash_erase_app_region_lowconf -> hal_flash_erase_image_region | confianza media | Borra 14 sectores 4K 0xF000-0x1CFFF (region de imagenes/datos NV, no codigo). Callers: OTA, epd_image_slot_table_init, h20 image_block_store, factory reset.
RESOLVE 0xCF4C | app_cfg_set_params_and_load_lowconf -> app_cfg_set_fields_and_reload | confianza media | Escribe 5 campos (+2,+3,+4 bytes; +0xD,+0xF words) en la struct de config de 18 B en 0x20002B83 y llama a app_cfg_load_with_crc_retry (recarga/verifica CRC de la config NV). Callers: app_epd_show_selected_image, app_proto_run_from_event, cmd 0xC0, app_cfg_apply_state_params. Semantica exacta de los campos sin fijar
RESOLVE 0x8CFA | crypto_aes_op4_single_block_lowconf -> crypto_aes_single_block_op4 | confianza media | AES de un bloque con el driver CRYPTO HW: semaforo global, abre periferico, crypto_key_allocate(key_blk[0]=len,key+1), param op=4, Crypto_Operations_noWait, copia resultado a data; ret 1 si a4==1 y exito. Callers: rx_pkt_cmd_dispatch_aes_auth y app_auth_token_verify (cifra token x4). Se mantiene 'op4' en el nombre: ECB-encrypt probable, no confirmado; hermana op5 en 0x8C7C
RESOLVE 0xDE3C | util_thunk_struct_set_fields_lowconf -> util_thunk_cb_set_fxn_arg | confianza media | Thunk a util_set_fields_8_4: p+8=a2 (puntero a funcion), p+4=a3 (arg), ret p. Los 4 callers (fsmActiveState x2, fsmChangePhyState, RFC_CPE0_IRQHandler) la llaman con p=RF_obj+0x70 y R1=handler (rf_hwi_cpe0_active_handler / hwiFxnCpe0ChangePhy), R2=arg/0: es el set del callback del Hwi CPE0 del driver RF. Campos exactos del struct no tipados
RESOLVE 0xDCFC | app_global_dword_get_lowconf -> rf_rx_cur_entry_get | confianza alta | Devuelve el puntero global g_rx_cur_entry (0x20002C34) = rfc_dataEntry_t RX actual del anillo (lo inicializa rf_queue_define_queue, lo avanza rf_rx_entry_advance_set_pending). Callers rf_rx_scan_collect_7b_entries, rf_rx_beacon_6b, rf_rx_adv_wait_pkt hacen entry+8 = payload. Global renombrado g_rx_cur_entry
RESOLVE 0xCB80 | app_clock_stop_and_reset_state_lowconf -> app_clock_timeout_stop_reset_flags | confianza media | Contraparte de app_clock_set_mode_timeout: Clock_stop del mismo Clock (0x20004144) y reset de flags: [0x20004143]=0 (flag timeout/expirado, lo pone el callback app_clock_cb_rx_state_retry_event_post), [0x20003C4B]=1, [0x20003C4A]=0 (estado del dispatcher RX AES/auth). Usada en el polling SSI (app_rx_ctx_reset_start_clock30 arma 30 ticks, espera ctx[6] o status SSI&0x60). Significado fino de 0x20003C4A/4B sin fijar
RESOLVE 0xAD52 | util_pop_fragment_AD52_lowconf -> (absorbida en hal_ssi1_write_byte_flush_rx 0xAD14) | confianza alta | No era funcion: cola 'MOVS R0,#0xFF; POP' de hal_ssi1_write_byte_flush_rx (salida por timeout cuando byte_20004143==1, el flag del Clock timeout). Frontera corregida con del_func + set_func_end(0xAD14,0xAD56); sin parchear bytes. Los 'callers' en 0x16E/0x174 son codigo falso en zona de parches RF
RESOLVE 0xAC74 | app_cfg_crc16_compute_lowconf -> app_aes_sel_record_store_flash | confianza media | Construye registro de 37 B: [g_aes_key_sel (1B)] + 34 B desde g_aes_key_sel+0x12 + CRC16-CCITT (35 B) y lo escribe en flash pagina 0x1D000 offset 0xA00 con reintentos (app_flash_1D000_write_off_A00_crc_retry3). Callers: app_cfg_pkt_* (almacen de paquetes de config OTA). Frontera corregida (fragmento 0xACA6 absorbido, set_func_end 0xACC0). Contenido de los 34 B (claves AES?) sin confirmar
RESOLVE 0xACA6 | app_copy_mem_checkcrc_retry3_stub_lowconf -> (absorbida en app_aes_sel_record_store_flash 0xAC74) | confianza alta | Era la cola mal delimitada de la funcion anterior; del_func, sin parchear bytes
RESOLVE 0x8BFC | app_params_sanitize_lowconf -> app_led_pattern_params_load_sanitize | confianza media | Carga el patron LED en la struct 0x20002BA7 (la que consume app_led_pattern_play_sem_pend: +0 repeticiones, +2/+3 tiempos on/off x3000 ticks, +4 u16 pausa, +8 dword de nibbles de mascara) desde una de dos fuentes (use_alt: 0x20002B08 o 0x20002AD6+), fuerza los campos 0 a 1, repeticiones=(v-1)/2 y acumula 2*(pausa*rep) en el dword 0x20002A93. Callers: boton/dispatch de flags, cmd 'P/R' LED, params_update. Semantica del acumulador 0x20002A93 y de las fuentes sin fijar
RESOLVE 0x770C | app_busy_flags_clear_and_notify_lowconf -> rf_busy_flags_clear_notify_radio_free | confianza media | Driver RF TI (RF.c): con Hwi off limpia 'mask' del byte de busy flags del RF_Object (+392); si ningun cliente/cmd (obj+340/+344, +0x188) sigue ocupado, invoca el callback pendiente (+0x17C): cb[5](obj,0,0,0x800000) = RF_EventRadioFree (1<<23), o cb[7](obj,2,0) si flags&2; luego limpia el pendiente. Callers: fsmActiveState, rf_cmd_done_callback_pop, rf_cmdq_idle_stop_timers, thunk app_busy_flags_clear_7_ret. Layout del objeto RF sin tipar
RESOLVE 0x6688 | nv_flash_fill_range_rmw_lowconf -> nv_flash_erase_range_preserve_rmw | confianza alta | Borra logicamente el rango (addr,len) de flash a 0xFF preservando el resto de los sectores 4K tocados: lee sector(es) a buffer en pila (4K), memfill 0xFF (MOVS #0xFF, el decompilador mostraba &loc_FE+1), erase sector (hal_flash_erase_sector_led_indicated via util_for_each_4k_chunk) y reprograma con cb (=Task_disable + ProgramFlash ROM con LED). Callers: nv_image_slot_write_chunk, app_img_chunked_rx_store_to_nv, app_nv_slot_clear
NOTA | 0xC74C 'cb' = wrapper flash-program (Task_disable + ProgramFlash ROM + LEDs); sin renombrar en este lote
RESOLVE 0x64 | sys_thunk_to_off_6C_lowconf -> sys_thunk_to_off_6C_hard | confianza hard | Thunk 'LDR R0,=0x9D5; BX R0' (via off_6C). El destino 0x9D4 en FLASH NO es codigo valido (bytes basura/datos, sin func) y solo lo referencian este thunk, el thunk gemelo 0xC0 y una ref ROM en 0x100198F4; 0x20002C80/0x20003DFC/0x20003E00 contienen 0x64 como puntero RAM. Parece hook ROM->parche en la zona de arranque. Para cerrar hace falta: dump de ROM real (0x10000000) con la funcion en 0x100198F4 o volcado de memoria en runtime/CCFG que muestre que hay en 0x9D4; sin eso no se puede nombrar. Su caller 0x70 (sys_thunk_6c_loop_until_zero_lowconf) espera *0x40041100==0
RESOLVE 0xDA82 | app_global_prev_word_set_lowconf -> rts_register_lock | confianza media | Instala la funcion de lock del runtime C (TI _register_lock): guarda en 0x200044C8 el puntero que BIOS_startFunc le pasa (rtsgate enter). Pareja de 0xDA7C.
RESOLVE 0xDA7C | app_global_word_set_lowconf -> rts_register_unlock | confianza media | Instala la funcion de unlock del runtime C (TI _register_unlock): guarda en 0x200044CC (rtsgate leave/refcount_dec). Pareja de 0xDA82. Orden lock/unlock inferido del orden de llamada en 0xD1E8.
RESOLVE 0xC1C4 | app_list_copy_current_and_advance_lowconf -> rf_rx_latch_entry_copy_payload | confianza media | Entrada RF dataEntry actual: [4]=status, [6..7]=length, datos en +8 (layout rfc_dataEntry). Guarda cur/payload en globales y, si status!=0 (entry finalizada), copia payload a buffer local y avanza la cola. Callers rf_rx_*.
RESOLVE 0xBDB4 | app_list_tail_check_0x809_lowconf -> app_list_tail_check_0x809_hard | confianza hard | Recorre cola de comandos del RF driver (RF_Object) al ultimo nodo; test de (state&0xF)==0 y commandNo==0x809 (posible CMD_SYNC_STOP_RAT). Haria falta el codigo fuente RF.c/RF.h del SDK simplelink_cc2640r2 1_00_00_22 y rf_common_cmd.h para confirmar ID y layout de RF_Object/RF_Cmd.
RESOLVE 0xA248 | nv_file_write_checked_lowconf -> nv_buf_write_clamped | confianza media | write(h,off,src,len): recorta len con get_validated_buffer_capacity, escribe por trozos de 4K, actualiza size[h] si crece y marca dirty. Callers app_cmd_h40_data_chunk_store (chunks OTA a NV). Callback off_A29C sin identificar (no bloquea el nombre).
RESOLVE 0x8C7C | crypto_aes_op5_single_block_lowconf -> crypto_aes_op5_single_block_hard | confianza hard | Usa CRYPTO op byte=5 con msgIn=16B ceros y Nonce=a2; salida copiada a a2. No se sabe si op5 es ECB/CTR/otro (cifra vs descifra). Haria falta la fuente de la driver ROM CRYPTO (crypto_driverlib/Crypto ROM API, CRYPTO_ccm_param opcodes) o test vectors con el gateway.
RESOLVE 0x4BDC | app_clocks_power_init_once_lowconf -> drv_power_init_once | confianza media | Init perezosa (flag) del modulo Power CC26XX: construye 3 Clocks SYS/BIOS, lee bit de registro y fija Power_setConstraint. Llamada desde rf_open_instance, pin_init y board init (patron Power_init). Callbacks de clock sin identificar.
RESOLVE 0xDE80 | osal_queue_get_slot_init_thunk_lowconf -> osal_swi_instance_init_thunk | confianza media | Thunk a 0xC3CC: init de objeto SYS/BIOS (prio -1->5, mask=1<<prio, readyQ via Queue_Object__get, bajo BASEPRI) = patron Swi_Instance_init. Caller rf_control (x2).
RESOLVE 0xDC08 | app_global_u8_times_200_lowconf -> app_session_timeout_x200_get | confianza media | Devuelve 200*g_proto_session_timeout_s (u16). Callers app_ota_wake_prepare_and_wait y app_session_open_validate: timeout de sesion en unidades de 200 (ms presumiblemente).
RESOLVE 0xDB98 | app_global_16b_copy_set_lowconf -> rf_rfcram_copy16_set | confianza media | memcpy de 16 B a 0x21000018, que cae en segmento RFC_RAM (RAM del RF core). Callers fsmSetupState/fsmChangePhyState del RF driver. Contenido exacto de los 16 B no determinado.
RESOLVE 0xDA68 | app_rf_set_freq_channel_lowconf -> app_rf_set_phy_mode_2401mhz | confianza media | Wrapper de rf_set_phy_mode_freq_txpower(a1, phy_mode byte 0x20004141, 2401 MHz (=2400+canal2/2), 0). Callers app_rf_adv_burst_or_sync_step y app_rf_set_chan0_then_sleep.
RESOLVE 0xD3F4 | app_byte_matches_or_flag_lowconf -> app_id_match_or_status_nonzero | confianza media | Devuelve byte_20002C29==a1 || g_proto_status!=0. Solo caller app_cmd_h60_query_resp (resp_cmd 13/14 con id&0x1F). Rol de byte_20002C29 (id esperado) por confirmar.
RESOLVE 0xD2EC | app_task_restore_with_hook_lowconf -> power_sleep_restore_with_swi_hook | confianza media | Rama de error/fin de power_sleep (PowerCC26XX_sleep): llama hook global (Swi_restoreHwi) si !=0 y luego restore del kernel con key guardada.
RESOLVE 0xD200 | app_global_word_reset_if_set_lowconf -> bios_rts_locks_reset_to_nop | confianza media | Si el global del gate RTS (0x200001A8) !=0 reinstala lock/unlock del runtime C con nullsub_10 (patron BIOS exit/rtsGate). Callers: boot y sys_bios_exit_func.
RESOLVE 0xCCF4 | hal_irq_locked_wait_flag_call_lowconf -> hal_aux_smph_locked_call | confianza alta | IRQ off, espera AUX_SMPH_SMPH0 (0x400C8000, AUXSMPHAcquire), llama cb (HFSourceSafeSwitch), libera semaforo escribiendo 1.
RESOLVE 0xCCCC | util_dlist_enqueue_job_lowconf -> power_register_notify | confianza alta | Power_registerNotify(obj,eventTypes,notifyFxn,clientArg): -3 (EINVALIDPOINTER) si obj/fxn nulos; rellena +8/+0xC/+0x10 y encola en lista. Caller rf_open_instance.
RESOLVE 0xCC54 | app_radio_tx_load_start_wait_lowconf -> app_ssi1_tx_load_start_wait | confianza media | Carga buf en FIFO via SSI1 (cmd 0x80), reg4=0x55 (start) y espera ctx[6]!=0 o reg7 bit3 (err 11). Prefijo radio eliminado: es chip externo por SSI1; identidad del chip no confirmada.
RESOLVE 0xCC2C | hal_hwi_mask_bit_clear_lowconf -> crypto_release_key | confianza media | CryptoCC26XX_releaseKey: con Hwi off limpia bit *keyRef de la mascara keystore (obj+8) y keyRef=-1. Callers: ops AES.
RESOLVE 0xC918 | app_slot_mask_set_if_match_lowconf -> drv_pin_clear_gpio_evflag_if_owner | confianza media | Si idx<count y estado[idx+37]==handle, escribe 1<<idx en 0x600220E0 (alias de GPIO EVFLAGS 0x400220E0, W1C) = limpia evento pendiente del DIO; ret 0, si no 2. Alias 0x6... inferido de memoria del TRM.
RESOLVE 0xC0F4 | hal_pin_setiocfg_dup_arg_lowconf -> hal_pin_enable_both_edge_int_dup_pin | confianza media | Stub MOV R2,R1 que cae en hal_pin_enable_both_edge_int_if_owner(handle,pin,pin).
RESOLVE 0xBF04 | app_pin13_enable_set_lowconf -> app_pin13_irq_set_hard | confianza hard | Camino disable llama la misma funcion de habilitar flancos con a2 no claro; decompilacion pierde args. Hace falta esquema/placa (funcion de DIO13) y desensamblado de callers 0x1920/0xbb7a para confirmar valores 0x8000000D/0x8005000D.
RESOLVE 0xC6BC | app_copy_entries_until_25_lowconf -> app_copy_entries_until_25_hard | confianza hard | Copia 68 B de flash 0x1D500 a 0x20003EB4 hasta byte==25. Hace falta formato del registro/estructura (config de pantalla/RF) de otro dispositivo o gateway para saber que es el 25.
RESOLVE 0xB4F4 | hal_ssi_config_set_exp_clk_tail_lowconf (+ hal_ssi_config_set_exp_clk_thunk_lowconf 0xB4EC) -> hal_ssi_config_set_exp_clk | confianza alta | SSIConfigSetExpClk(base,clk,protocol,mode,bitrate,datawidth). Limites unidos: func 0xB4EC-0xB52E (eliminada la cola 0xB4F4, sin parchear bytes).
RESOLVE 0xB0E4 | hal_ssi1_ext_rx_poll_read_pkt_lowconf -> hal_ssi1_ext_rx_poll_read_pkt | confianza media | Sondea reg 7 flag 0x10, lee longitud reg 2 &0x3F (min 3) y vuelca paquete via cmd 0xA0. Chip externo sin identificar (no necesario para el nombre).
RESOLVE 0xB054 | app_gfx_write_entry_if_changed_lowconf -> app_img_entry_commit_if_not_blank | confianza media | Entrada 10 B de tabla de imagenes (0x20003FC1): si tipo<8/0xFF y 6 primeros bytes != FF*6 los escribe al buffer NV entry[1]. Callers store_to_nv. Destino exacto inferido.
RESOLVE 0xAFC4 | app_params_defaults_init_lowconf -> app_led_pattern_params_defaults_init | confianza media | Defaults del bloque LED de 21 B (0x20002B08) cargado/CRC en app_params_load_validate_crc_retry3 y saneado en app_led_pattern_params_load_sanitize. Campos sin detallar.
RESOLVE 0xAEDC | hal_rx_read_bytes_lowconf -> hal_ssi1_rx_read_bytes | confianza alta | Lee len bytes SSI1: dummy 0 en TX + DR tras RNE; ret 255 abort, -1 TX llena.
RESOLVE 0xDC48 | util_set_field_8_if_flag2_lowconf -> hal_ssi1_put_data_nonblocking | confianza alta | SSIDataPutNonBlocking(0x40008000): si SR.TNF escribe DR, ret 1/0. (Resuelta como dependencia de 0xAEDC.)
RESOLVE 0xAC24 | app_params_update_post_sem_lowconf -> app_led_params_apply_post_sems | confianza media | Re-sanea params LED (0x20002AD6) y postea los semaforos del patron LED (0x20000210, 0x2000020C de app_led_task_pattern_loop).
RESOLVE 0xA9A0 | app_state_tables_reset_lowconf -> app_ota_session_state_reset | confianza media | Reset de sesion OTA/imagen: 0x2EE B a 0xFF, g_proto_status=0, resp reset, buffers 6 B a 0. Callers: app_ota_wake_prepare_and_wait, app_cmd_h20_image_block_store.
RESOLVE 0x987C | app_osc_switch_restart_clock_by_flag_lowconf -> app_osc_switch_restart_clock_by_flag_hard | confianza hard | Paso de power_sleep con OSC HF; hace falta PowerCC26XX.c del SDK 1.00.00.22 y layout de tablas de funciones ROM (0x160/0x10C/0x16C) para precisar.
RESOLVE 0x9738 | hal_hf_osc_rtc_calibrate_lowconf -> power_xosc_hf_safe_switch_update_startup_est | confianza media | HFSourceSafeSwitch si XOSC lista + estimador de arranque XOSC_HF con AON_RTC. Bit DDI 0x34 inferido.
RESOLVE 0x6338 | hal_periph_open_refcount_lowconf -> crypto_open | confianza media | CryptoCC26XX_open: refcount/exclusivo, Hwi, 2 sem binarios, power dep + notify. Callers crypto_aes_single_block_op4/op5.
RESOLVE 0xB09C | osal_timer_set_next_tick_lowconf -> timer_rtc_ch0_set_compare_clamped | confianza media | Con IRQ off lee el tick actual (tabla AON_EVENT +0x2C) y escribe AON_RTC_CH0CMP (0x40092018) forzando objetivo >= now+6. Callee de app_time_schedule_next_period_lowconf (trampolin Clock_TimerProxy_setNextTick__E): es el setNextTick del Timer RTC de SYS/BIOS.
RESOLVE 0x3FC8 | rf_tx_cfg_pkt_26b_repeat_lowconf -> rf_tx_beacon_pkt26_repeat | confianza media | Construye paquete propietario de 26 B (byte0=tipo a1, campos de g_rf_object/config, flags, CRC16-CCITT) y lo emite a2 veces en canal 2401 modo 0 via rf_prop_tx_adv_run_sync; cuelga si falla. Callers: dispatch de eventos y app_rf_adv_burst_or_sync_step (evento 0x4, rafagas TX). Semantica de cada campo sin cerrar.
RESOLVE 0xB0 | boot_trampoline_to_loc_b286_lowconf -> boot_trampoline_to_loc_b286_hard | confianza hard | Stub PUSH{R4-R6,LR}; MOV R5,R3; BX loc_B286 (mitad de Reset_Handler 0xB280). Probable ROM-patch/stub mal desensamblado en 0xB0..0x24E. Hace falta la imagen ROM (o doc de patch ROM de CC26xx) para saber el contrato de la tabla de stubs.
RESOLVE 0x1F294 | boot_main_oad_then_power_down_lowconf -> boot_main_oad_then_power_down | confianza media | main del bootloader/OAD (entrada crt_c_int00_boot 0x1F264): EnablePRCM, boot_oad_main, secuencia de power-down.
RESOLVE 0x1F1F0 | crt_call_main_with_args_lowconf -> boot_args_main | confianza media | _args_main de la RTS TI del bootloader: carga argc/argv si la tabla != -1 y llama al main del boot (boot_main_oad_then_power_down). Unico caller crt_c_int00_boot.
RESOLVE 0x1F160 | app_flash_marker_byte_is_0x40_lowconf -> app_flash_marker_byte_is_0x40_hard | confianza hard | Lee 1 byte de flash en 0x1DA40 (0xFF en la imagen) y compara con 0x40. Hace falta la especificacion del header/flags del bootloader OAD (o la herramienta de flasheo) para saber que marca 0x40 y quien la escribe.
RESOLVE 0x1F07C | app_flash_signature_check_lowconf -> app_flash_signature_check_hard | confianza hard | Copia 19 B de flash (0x1D573) a RAM y compara un dword con constante. Hace falta la especificacion del formato de firma/cabecera de imagen del fabricante para nombrar el significado.
RESOLVE 0x1EB64 | hal_vims_prcm_power_down_seq_lowconf -> hal_vims_off_prcm_deep_sleep_seq | confianza media | Secuencia de parada del bootloader: PRCMPowerDomainOff(0x20), VIMSModeSet(modo 3=OFF), PRCMDeepSleep via tablas ROM. Caller boot_main_oad_then_power_down.
RESOLVE 0x1EA40 | app_select_ops_by_flag_and_call_lowconf -> app_select_ops_by_flag_and_call_hard | confianza hard | Copia 4 B, bit24 elige una de dos tablas de ops y llama a (*ops)[5]. Hace falta saber que son las tablas de ops (dos variantes de imagen/flash?) y el flag: requiere spec del bootloader OAD o la imagen del boot completa/otros dispositivos.
RESOLVE 0x1E390 | boot_oad_main_lowconf -> boot_oad_main | confianza media | Logica principal del bootloader OAD: strncmp firma en 0x10000, DIO2, marcador 0x40; si procede borra 0xF000+0xC000, valida y copia imagen (oad_image_validate_and_copy), senala con nullsub_3 y apaga dominio/halt. Subchecks quedan _hard.
RESOLVE 0xDCCC | util_fixed_point_sq_sub_lowconf -> util_fixed_point_sq_sub | confianza media | término cuadrático Q-fijo en corrección de temperatura de calibración RCOSC (auxISR)
RESOLVE 0xDB78 | hal_reg_wait_bit0_clear_read_next_lowconf -> hal_aux_adc_fifo_read_blocking | confianza media | AUXADCReadFifo (ADCFIFOSTAT/ADCFIFO 0x400C9014/18)
RESOLVE 0xDB68 | hal_reg_write_1_then_0_lowconf -> hal_aux_adc_ctl_bit1_pulse_hard | hard | falta mapa de registros AUX_ANAIF del TRM para confirmar que 0x400C9010 bit1 es el trigger
RESOLVE 0xDA2C | app_counter_wrap_above_150_lowconf -> app_proto_status_wrap_above_150 | confianza media | g_proto_status>150 -> 0 en estado 0x24 de la FSM
RESOLVE 0xD684 | util_set_flag_copy_u16_ret3_lowconf -> app_rx_reply_sw_6a82_crc_fail | confianza media | CRC fail en poll SSI: status word 6A82 y ret 3
RESOLVE 0xD668 | util_match_or_flag_if_less_lowconf -> app_xfer_count_complete_check | confianza media | recibido vs esperado; exceso -> g_proto_status=1; caller en ruta app_nv_slot_prepare_and_load_cfg
RESOLVE 0xD4F4 | app_lookup_timeout_by_mode_lowconf -> Power_getTransitionLatency | confianza alta | standby 750(RESUME)/1000(TOTAL) us, usado por PowerCC26XX_standbyPolicy
RESOLVE 0xD4B8 | hal_ssi1_send_ce_55_after_dio4_pulse_lowconf -> hal_ssi1_cs_dio4_cmd_ce_55 | confianza media | CS DIO4 + bytes CE 55 por SSI1; rol del periférico no confirmado
RESOLVE 0xD47C | hal_ssi1_cmd_a0_read_bytes_lowconf -> hal_ssi1_cs_dio4_cmd_a0_read_bytes | confianza media | CS DIO4 + cmd A0 + lectura de N bytes
RESOLVE 0xD224 | sys_hook_udiv_by_obj_u64_sat_lowconf -> sys_hook_udiv_by_obj_u64_sat_hard | hard | falta mapa de símbolos del ROM sysbios y origen de 0x7E90

RESOLVE 0xD1DC | app_globals_set_if_flag_lowconf -> ti_sysbios_BIOS_registerRTSLock | confianza alta | Instala rts lock/unlock (BIOS_startFunc: si rtsGateType!=0 registra _register_lock/_register_unlock). Patron estandar SYS/BIOS.
RESOLVE 0xCF74 | app_init_state_tables_and_pins_lowconf -> app_init_state_tables_and_pins | confianza media | Secuencia de init llamada desde app_init_sequence (0x4D28): tablas de entradas/EPD slots, reload cfg, NV reset, pines, clocks, batmon, cfg key16. Algunos callees aun lowconf pero el rol de secuencia es claro.
RESOLVE 0xD008 | hal_osc_switch_then_store_rtc_lowconf -> hal_osc_switch_to_xosc_hf_store_rtc | confianza media | OSCClockSourceSet(3,1) -> XOSC_HF y guarda AON_RTC compare actual en 0x20002B50. Accion verificada; uso posterior de la global no confirmado.
RESOLVE 0xC9C8 | app_clock_create_a_init_lowconf -> app_clock_create_clear_flag_timer | confianza media | Clock_create(cb=app_global_flag_clear_ret0, 0x186A0 ticks); handle en +0xC. Callback limpia byte 0x20004107, leido por proto SM.
RESOLVE 0xC9F4 | app_clock_create_b_init_lowconf -> app_clock_create_set_flag_timer | confianza media | Clock_create(cb=app_global_flag_set_ret1, 0x186A0 ticks); handle en +8. Callback pone byte 0x20004106, leido por proto SM.
RESOLVE 0xD0BC | app_clock_create_5000ticks_lowconf -> app_clock_create_evt800_retry_timer | confianza media | Clock_create 5000 ticks, handle en 0x20004144; callback postea Event 0x800 (RX/SSI) mientras estado==1 con contador de reintentos. Llamada desde app_pin_clock_state_init_lowconf.
RESOLVE 0xD098 | app_ringbuf_has_pending_lowconf -> app_slot_sel_or_mask_pending | confianza media | Devuelve (slot_a!=slot_b) || (bitmask_table[slot_b] & mask 0x20002B94); tabla 0xA95 = {1,2,4..0x80}. Usada por app_slot_poll_post_event_8000 para decidir Event 0x8000 (refresco EPD). Semantica exacta de slot_a/b = indices de imagen EPD (inferido).
RESOLVE 0xCD6C | app_timeout_check_reset_state_lowconf -> app_xfer_complete_reset_state | confianza media | Si app_xfer_count_complete_check(u16,u16) -> app_proto_resp_reset + memfill(estado,0,6) y ret 1. Llamada desde app_nv_slot_prepare_and_load_cfg.
RESOLVE 0xC970 | app_cfg_apply_state_params_lowconf -> app_cfg_apply_slot_params_clear_pending_bit | confianza media | Copia slot seleccionado (+3) a actual (+4), app_cfg_set_fields_and_reload, y escribe ~(1<<slot) en 0x20002B94 (mascara pendientes de d098). Llamada desde app_epd_show_selected_image.
RESOLVE 0xC8C0 | app_tbl_fill_0xfe_load12_lowconf -> rf_cpe_patch_vector_table_init | confianza media | Rellena 0x98 B con 0xFE en RFC_RAM (0x21000350..) y carga 12 entradas u16 de flash 0x9D8 con stride 8 en 0x210003EC (vectores de parche CPE). Llamada desde applyRfCorePatch(a1!=0). Destino verificado en segmento RFC_RAM.
RESOLVE 0xC4A8 | app_time_schedule_next_period_lowconf -> ti_sysbios_family_arm_cc26xx_Timer_setNextTick_impl | confianza media | next = obj.prev(+48)+n*period(+40), programa compare RTC ch0 y guarda 64b en obj+56; caller es el trampolin Clock_TimerProxy_setNextTick__E.
RESOLVE 0xC3CC | sysbios_sched_obj_init_prio_mask_readyq_lowconf -> ti_sysbios_knl_Swi_Instance_init_prio_mask_readyq | confianza media | Patron Swi_Instance_init bajo BASEPRI: prio -1->5, obj[5]=prio, obj[6]=1<<prio, obj[10]=readyQ.
RESOLVE 0xC1F8 | app_nv_slot_clear_lowconf -> app_nv_slot_erase_and_mark_dirty | confianza media | Slot<15: borra rango NV con nv_flash_erase_range_preserve_rmw, entrada=0, bit0 del flag dirty. Callees graphics_get_buffer_* parecen mal nombrados.
RESOLVE 0xC08C | hal_spin_wait_flag_then_ack_lowconf -> hal_aux_smph_acquire_adi_write_release | confianza media | Adquiere AUX_SMPH (0x400C8000), escribe 1 en ADI4 0x400CB019 y libera; sync del AUX ADC. Registro ADI4 +0x19 no confirmado.
RESOLVE 0xC01C | app_time_accum_wrap_12h_lowconf -> app_state4_accum_counter_wrap_43200 | confianza media | Estado==4: contador u16 += byte; a >=0xA8C0 pone a 0 y limpia otro global. Unidad (12h?) no confirmada.
RESOLVE 0xBE24 | rf_rx_cmd_9b_cached_addr_lowconf -> rf_rx_wait_pkt9_cached_addr | confianza media | Wrapper de rf_rx_adv_wait_pkt: canal=(b>>1)+2400, phy=b&1, timeout 5100, len 9.
RESOLVE 0xBAE4 | app_flag_set_if_byte_in_0x41_0x7f_lowconf -> app_flag_set_if_byte_in_0x41_0x7f_hard | confianza hard | Falta saber que dato hay en 0xE184 y que consume el flag; caller 0xD38A sin funcion.
RESOLVE 0xB9A8 | app_hf_osc_calibrate_notify_lowconf -> app_hf_osc_calibrate_notify_hard | confianza hard | Faltan fuentes PowerCC26XX/RFCC26XX del SDK 1.00.00.22 o simbolos ROM para identificar punteros off_8 y evento 16.
RESOLVE 0xB96C | hal_ddi_field_read_critical_lowconf -> hal_ddi_field_read_critical_hard | confianza hard | Falta TRM/driverlib DDI0_OSC offset 0x34 y fuente PowerCC26XX para confirmar significado.
RESOLVE 0xB930 | hal_rf_core_regs_init_lowconf -> hal_rf_core_regs_init_hard | confianza hard | Falta mapa de registros RF core (0x40044100..0x4004410C) del TRM CC26x0 para identificar registros y valores.

RESOLVE 0xB7F8 | app_cfg_init_load_or_restore_lowconf -> app_cfg_init_load_or_restore | confianza media | Callees ya firmes; propósito claro
RESOLVE 0xB738 | app_obj_create_and_init_via_vfn_lowconf -> app_watchdog_open_and_start | confianza media | Watchdog open+setReload+start; handle limpiado en bucle principal
RESOLVE 0xB464 | app_cfg_periodic_save_check_lowconf -> app_cfg_daily_save_check | confianza media | umbral 86400 = guardado diario
RESOLVE 0xB3DC | app_pkt_build_status_26b_lowconf -> app_pkt_build_resp17_status_26b | confianza media | cmd 17 desde app_resp_build_26b_by_cmd
RESOLVE 0xB354 | app_pin_clock_state_init_lowconf -> app_pin_retry_clock_ssi_init | confianza media | nombre descriptivo del comportamiento
RESOLVE 0xB310 | gfx_crc16_verify_stored_lowconf -> app_crc16_verify_stored_err4 | confianza media | comportamiento claro
RESOLVE 0xB1B4 | hal_fn_tbl_wait_sample_lowconf -> app_power_sleep_osc_wait_sample_hard | confianza hard | necesita fuente SDK/layout ROM
RESOLVE 0xB170 | app_rx_ctx_reset_start_clock30_lowconf -> app_rx_ctx_wait_ssi_reg7_or_timeout | confianza media | nombre por comportamiento
RESOLVE 0xAF7C | app_rx_ctx_poll_retry_count_lowconf -> app_rx_ctx_ssi_reg3_retry_count | confianza media | nombre por comportamiento
RESOLVE 0xADF8 | app_nv_state_reset_rebuild_lowconf -> app_state_tables_reset_and_image_rebuild | confianza media | tablas en RAM, rebuild desde NV

RESOLVE 0xADAC | app_cfg_key16_update_flag_lowconf -> app_cfg_key16_update_flag_hard | confianza hard | Copia 18 B de cfg y compara bloque 16 B con otro de 16 B (args a1..a4); si coinciden pone dos flags a 1. Unico caller app_init_state_tables_and_pins. Falta: identidad de la clave/cfg y sentido de los flags; haria falta volcado de NV/config de un dispositivo real o doc del provisioning del gateway.
RESOLVE 0xAB34 | app_slot_check_reset_state_lowconf -> app_epd_slot_validate_reset_state | confianza media | Valida indice de slot (<8, byte +3 de estructura global) y resetea flags/contadores; ret 1 si v[idx+5]==idx, si no g_proto_status=2 y ret 0. Unico caller app_slot_poll_post_event_8000 (posteo de refresco EPD 0x8000). Nombre "epd_slot" inferido por el caller.
RESOLVE 0xAA44 | app_mode_combo_validate_lowconf -> app_mode_combo_validate_hard | confianza hard | Rechaza (g_proto_status=-103, ret 0) las combinaciones (hi=1,modo=1,lo=1) y (hi=0,modo=3,lo=1) del byte global 0x20004026; llamada en estado 17 de la FSM antes del descifrado AES. Falta: semantica del byte (version/tipo de cifrado) y del codigo -103; haria falta la especificacion del protocolo del gateway o capturas RF.
RESOLVE 0xA94C | app_minmax_track_run_cb_list_lowconf -> app_epd_temp_track_minmax_run_cbs | confianza media | Actualiza max/min con signo (+0x23/+0x24 de struct global) de epd_temperature_byte_low (confirmado por xrefs: EPD_ReadTemp/EPD_SSD_Init lo escriben) y, si arg!=0, ejecuta lista de callbacks indexada hasta 0xFF. Proposito de los callbacks no determinado.
RESOLVE 0xA8F8 | app_aes_block16_inplace_lowconf -> app_aes_block16_inplace | confianza media | AES sobre bloque de 16 B in-place con clave global de 17 B (+18) y flag de direccion a3 via crypto_aes_op5_single_block_hard; ret 1 ok/0 fallo, 1 sin operar si a2==0 o a3==0. Caller FSM estado 20. Cifra vs descifra segun a3 no confirmado.
RESOLVE 0xA744 | app_rf_set_chan0_then_sleep_lowconf -> app_evt_10000_rf_chan0_sleep_send_list | confianza media | Handler del evento 0x10000 (set chan0+sleep, ver CLAUDE.md): canal 0, Task_sleep(4000*n), envia lista de paquetes repetidos (app_rf_send_pkt_repeat x5) y para timers del cmdq. Caller app_main_task_fxn 0x5E72.
RESOLVE 0xA6EC | app_pkt_build_cfg8_words_26b_lowconf -> app_resp_build_pkt_type64_3_26b | confianza media | Construye respuesta de 26 B (tipo 64/3, 8 palabras stride 10 de una tabla, CRC16) para app_resp_build_26b_by_cmd. Contenido de la tabla no determinado.
RESOLVE 0xA694 | app_cmd_p_r_led_sem_post_lowconf -> app_cmd_p_r_led_sem_post_hard | confianza hard | Cmd ASCII p(112)/r(114) desde app_cmd_dispatch_by_id: LEDs on y post de semaforos. Falta: semantica de p/r y que tareas despiertan los semaforos; haria falta la lista de comandos del gateway.
RESOLVE 0xA424 | hal_lookup_by_id_9_lowconf -> hal_lookup_by_id_9_hard | confianza hard | Tabla de 9 valores indexada por ids 12,22,26,29,30,36,41,42,43; unico caller Hwi_HwiProxy startupDone. Falta: identidad de la tabla (config XDC/ROM de Hwi); haria falta la config .cfg/fuentes ROM de TI-RTOS.
RESOLVE 0xA3C8 | rf_tx_cached_pkt_26b_lowconf -> rf_tx_cached_pkt_26b | confianza media | TX de paquete 26 B de buffer global (bswap32, set_phy_mode_freq_txpower, rf_prop_tx_adv_run_sync); bucle infinito si falla (watchdog reset). Caller handshake retry pkt9.
RESOLVE 0xA0D4 | app_pkt_build_8words_26b_lowconf -> app_resp_build_type5_8words_26b | confianza media | Respuesta 26B tipo 5 (8 palabras stride 10 + CRC16); unico caller app_resp_build_26b_by_cmd. Semantica de campos por determinar.
RESOLVE 0xA074 | app_led_pattern_rotate_nibbles_repeat_lowconf -> app_led_pattern_rotate_nibbles_repeat | confianza media | Rota nibbles del patron LED y lo reproduce N veces; unico caller app_led_task_pattern_loop.
RESOLVE 0x9E84 | app_cmd_0xC0_set_params_event_80_lowconf -> app_cmd_0xC0_set_params_event_80 | confianza media | Cmd prefijo 0xC0 en app_cmd_dispatch_by_id; parametriza app_cfg_set_fields_and_reload y postea Event 0x80.
RESOLVE 0x9DBC | gfx_crc16_chunked_update_lowconf -> gfx_crc16_chunked_update | confianza media | CRC16-CCITT acumulado por bloques de 1024B sobre buffer gfx leido via gfx_buffer_write_clamped; a2==200 usa relleno 0xFE (plano virtual en blanco). Caller app_crc16_verify_stored_err4.
RESOLVE 0x9BC8 | power_temp_min_track_filter_lowconf -> power_temp_min_track_filter | confianza media | Lee temperatura AON BatMon, mantiene minimo con decaimiento temporal (AON_RTC_SEC); caller power_sleep. Rutina SDK exacta sin identificar.
RESOLVE 0x9A90 | app_slot_poll_post_event_8000_lowconf -> app_slot_poll_post_event_8000 | confianza media | Si slot valido y hay pendientes en ringbuf postea Event 0x8000 (refresco EPD); si no reinicia reloj. Caller app_main_task_fxn.
RESOLVE 0x9954 | app_aes_decrypt_block16_by_key_sel_lowconf -> app_aes_block16_by_key_sel_hard | confianza hard | Cifra/descifra 16B in-place con clave 17B elegida por selector (tabla off_99BC +0/17/34/51); caller app_proto_state_machine. Para cerrar: direccion cifrar/descifrar (callee crypto_aes_op5 es _hard) y claves/tabla -> captura RF de OTA + firmware del gateway o volcado de la clave.
RESOLVE 0x9810 | app_pkt_type_matches_state_lowconf -> app_pkt_type_matches_state | confianza media | Mapea pkt[4]&0xE0 a codigo de estado 9..17 y compara con el byte de estado global; ret 1 si coincide. Caller app_cmd_h60_query_resp. Semantica de los codigos 9..17 pendiente (cabo suelto).
RESOLVE 0x97A4 | app_crypto_try_acquire_power_lowconf -> power_try_acquire_dep14_hard | confianza hard | Reserva con flag protegido por Hwi + Power_setConstraint(2)+power_set_dependency(14); selector 2 de power_op_dispatch_by_sel. Para cerrar: cabeceras PowerCC26XX del SDK (enum de dependencias, confirmar si 14 es CRYPTO) y el rol del flag +0xE2; el nombre 'crypto' previo no estaba verificado.
RESOLVE 0x96C8 | app_state_countdown_step_lowconf -> app_state_countdown_step | confianza media | a1 es contador: 0 -> para reloj, fija estado FSM 28, Event_post(8) y reinicia reloj A(180); 1 -> LED0 apagado 3 s y encendido. Caller app_rf_tx_rx_retry_pkt9_handshake (reintentos del handshake pkt9).
RESOLVE 0x9578 | app_pkt_build_bitmap_26b_lowconf -> app_resp_build_bitmap_cmd11_12_26b | confianza media | caller unico app_resp_build_26b_by_cmd (estado 22, resp_cmd 11/12); paquete 26B con lista de bits activos o codigo 64/4 + CRC16 en +24
RESOLVE 0x9494 | app_rf_tx_rx_retry_pkt9_handshake_lowconf -> app_rf_tx_retry_until_pkt9_ack | confianza media | callees ya resueltos (tx 26B cacheado, rx pkt9, validate crc16); 10 reintentos, fallo -> LED0 + sleep 3000
RESOLVE 0x9420 | rtc_aon_wakeup_event_arm_isr_hook_lowconf -> rtc_timer_start_arm_wakeup_event | confianza media | unico caller Clock_TimerProxy_startup__E; patron Timer start cc26xx (IntPendClear AON_RTC, AONEventMcuWakeUpSet)
RESOLVE 0x93AC | app_cfg_tables_patch_nibble_lowconf -> rf_ble5_setup_patch_frontend_trim | confianza media | magic 0x1820 = CMD_BLE5_RADIO_SETUP; parchea bits16-19 de entrada 0x44F80002 en overrides con FCFG1_CONFIG_RF_FRONTEND[27:24]. Cierra cabo suelto de rfc_CMD_BLE5_RADIO_SETUP_t (offsets +20/+24/+28 overrides)
RESOLVE 0x92BC | app_pkt_build_ack_mask_26b_lowconf -> app_resp_build_cmd9_block_mask_26b | confianza media | unico caller app_resp_build_26b_by_cmd (resp_cmd 9); estructura del paquete clara, semantica ack/mascara OTA hipotesis
RESOLVE 0x8FE4 | app_rx_session_reset_alloc_slot_lowconf -> app_rx_session_reset_alloc_nv_slot | confianza media | caller app_cmd_h40_data_chunk_store; callees de slot NV ya firmes
RESOLVE 0x8868 | app_nv_slot_prepare_and_load_cfg_lowconf -> app_evt_40_nv_slot_prepare_and_load_cfg | confianza media | handler del bit 0x40 en app_main_task_fxn; guarda chunk a NV y recarga cfg con CRC
RESOLVE 0x8014 | hal_reg_write3_wait_ready_lowconf -> hal_aux_adc_disable | confianza media | cierre ADC AUX (patron AUXADCDisable), caller hal_aux_adc_convert
RESOLVE 0x82F4 | app_clock_restart_cfg_timeout_lowconf -> app_clock_restart_from_node_cfg_interval | confianza media | estado 35 FSM; Clock_stop/setTimeout/start con intervalo derivado de g_node_radio_ids y g_clock_tick_period_us
RESOLVE 0x75C8 | app_auth_token_verify_aes_crc_lowconf -> app_auth_token_verify_aes_crc | confianza media | caller app_bcn_h20_slot_cmd; token 4B nonce + 2B MAC (AES single block + CRC16); clave/global de 4B de origen desconocido
RESOLVE 0x71BC | app_rf_adv_burst_or_sync_step_lowconf -> app_rf_adv_burst_or_sync_step | confianza media | handler evento 0x4 en app_main_task_fxn (firmware-architecture.md ya lo lista); ráfagas TX en modo 1, beacon 0x81/cfg 0x84 en caso contrario
RESOLVE 0x6A7C | hal_aux_regs_write_seq_busywait_lowconf -> hal_aux_adc_enable_sync | confianza media | patrón AUXADCEnableSync; SMPH 0x400C8000, ADI4 0x400CB000, ANAIF 0x400C6000; caller hal_aux_adc_convert
RESOLVE 0x60A4 | app_event_flags_dispatch_lowconf -> app_button_action_dispatch | confianza media | evento 0x2 pulsador DIO21; máscara word_20002B19 (escritor no localizado)
RESOLVE 0x5CF0 | app_cfg_dedup_entries_save_lowconf -> app_scan_results_dedup_save | confianza media | estado 35 FSM; dedup de entradas 7B del escaneo dual-PHY y guardado cfg+flash
RESOLVE 0x5C00 | app_blocks_nonzero_mask_build_lowconf -> app_blocks_nonzero_mask_build | confianza media | máscara bit=bloque no nulo; usada en respuesta cmd9 (estado 22); semántica OTA recibido = hipótesis
RESOLVE 0x4948 | app_ota_image_verify_or_halt_lowconf -> app_ota_image_verify_and_reset | confianza media | evento 0x2000; cabecera 0xF000 CRC16+MD5; si valida escribe registro 0x1D000+0x600 y reset, si no borra región imagen (la rama 'halt' es en realidad system reset)
RESOLVE 0x18C4 | app_rx_ctx_state_poll_loop_lowconf -> app_nfc_t4t_session_loop | confianza media | evento 0x800; front-end NFC por SSI1, APDUs ISO7816 (A4/B0/D6, SW 9000/6A82), SetUp_NFC_PINS
RESOLVE 0x2980 | app_rx_pkt_cmd_dispatch_aes_auth_lowconf -> app_nfc_cmd_dispatch_aes_auth | confianza media | cmds propietarios NFC, challenge-response AES-128 (cmd2/cmd8), cmd6 datos SSI1 cifrados
RESOLVE 0x1C8 | boot_get_global_ptr_lowconf -> boot_id_switch_case_0b_ret_ptr | confianza media | fragmento de switch de arranque (caso 0xB -> 0x210004F9), no función independiente
RESOLVE 0xBC | sys_call_off_C4_thunk_lowconf -> sys_call_off_C4_thunk_hard | confianza hard | thunk a 0x9D4 (datos/basura); necesita volcado de ROM/bootloader del dispositivo

RESOLVE 0x1D8 | boot_pre_init_dispatch_lowconf -> boot_pre_init_dispatch_hard | confianza hard | [hard] Parche tipo ROM-patch en zona de arranque (lee flags RAM 0x21000144 +0x4E/+0x14, ajusta modo a4&~1, a4==6 caso especial, salta a trampolin ROM loc_b286). Falta para cerrar: imagen ROM del CC2640R2F (desensamblado ROM en 0xB286 / tabla de ROM patches) para saber que funcion ROM parchea y la estructura 0x21000144. Unico xref (0x1eef6) es espurio.
RESOLVE 0x1F21C | app_global_ptr_slot_set_lowconf -> crt_exit_hook_slot_set | confianza media | [media] Setter *0x20002028=arg. 0x20002028 lo lee crt_exit_run_handlers (ultimo hook de exit() del RTS TI). Sin callers (codigo muerto de RTS).
RESOLVE 0x1F222 | app_global_ptr_prev_slot_set_lowconf -> crt_exit_hook_slot_prev_set | confianza media | [media] Setter *0x20002024=arg, slot contiguo al hook de exit 0x20002028 (crt_exit_run_handlers). Sin callers (RTS muerto).
RESOLVE 0xDE8C | app_stub_ret0_lowconf -> app_stub_ret0 | confianza alta | [alta] Stub return 0; slot en tabla de callbacks RAM 0x20003EAC. Rol del slot no determinado, el nombre describe solo el comportamiento.
RESOLVE 0xDE84 | j_app_state_reset_check_default_lowconf -> j_app_proto_fallback_state_reset | confianza alta | [alta] Thunk B.W a app_proto_fallback_state_reset (slot en tabla cerca de g_proto_handler_table/app_bcn_h80_nop).
RESOLVE 0xDDCC | app_stub_ret_minus1_lowconf -> app_stub_ret_minus1 | confianza alta | [alta] Stub return -1; 6 entradas de tabla de handlers 0x8ac..0x8d0 junto a app_img_single_rx_store_to_nv (placeholder de opcion no soportada). Semantica exacta del -1 sin confirmar.
RESOLVE 0xDDC6 | app_busy_flags_clear_7_ret_lowconf -> rf_cb_busy_flags_clear_7 | confianza alta | [alta] Wrapper de rf_busy_flags_clear_notify_radio_free(7); usado en rf_open_instance y como callback RAM 0x20002738.
RESOLVE 0xDDA8 | app_stub_ret_minus2_lowconf -> app_stub_ret_minus2 | confianza alta | [alta] Stub return -2 (como return_error_minus_two); slot 0x9AC de tabla junto a hal_aux_adc_convert/get_temp. Rol del slot sin confirmar.
RESOLVE 0xDDA0 | app_ctx_clear_byte8_ret0_lowconf -> crypto_cb_clear_byte8_ret0 | confianza media | [media] Callback en tabla de crypto_open (junto a CRYPTO_IRQHandler): limpia byte+8 de **a3 y devuelve 0.
RESOLVE 0xDD98 | app_ctx_clear_ptr_field4_lowconf -> app_ctx_clear_ptr_field4 | confianza media | [media] Limpia el byte apuntado por ctx+4. Entrada de tabla de funciones en 0x980 (vecinos WDT/hal_timer). Nombre por comportamiento; rol en la tabla sin confirmar.

RESOLVE 0x70 | sys_thunk_6c_loop_until_zero_lowconf -> sys_thunk_6c_loop_until_zero_hard | confianza hard | Código del blob de parche CPE (RF core M0, literales a RFC_DBELL 0x40041100 / RFC_RAM 0x21000000), desensamblado como M3. Haría falta: ROM del RF core (CPE ROM, thunks off_6C) o el .bin del parche con
RESOLVE 0xC8 | rf_patch_cfg_block19_fixup_lowconf -> rf_patch_cfg_block19_fixup_hard | confianza hard | Blob de parche CPE (M0). Fn indirecta off_254=0xCB37 y struct en RFC_RAM 0x21000144 no identificables sin la ROM del RF core / fuente del parche CPE de TI.
RESOLVE 0xEE | boot_stub_wrapper_flag_toggle_call_lowconf -> boot_stub_wrapper_flag_toggle_call_hard | confianza hard | Blob de parche CPE (M0). Struct RFC_RAM 0x21000144/0x210000A8 y fn indirecta 0xC8EB: requiere ROM del RF core / fuente del parche.
RESOLVE 0x128 | boot_stub_post_call_adjust_field_lowconf -> boot_stub_post_call_adjust_field_hard | confianza hard | Hermana de 0xC8; blob de parche CPE (M0). Fn indirecta 0xB4F5 y struct RFC_RAM: requiere ROM del RF core.
RESOLVE 0x154 | rf_patch_pop_fragment_call_lowconf -> rf_patch_pop_fragment_call_hard | confianza hard | Blob de parche CPE (M0): si bit5 de byte 0x21000197 pone máscara 0x2020 en halfword 0x210000C0, llama util_pop_fragment_AD52 y restaura. Semántica del campo requiere ROM del RF core.
RESOLVE 0x178 | rf_patch_copy_mem_crc_flag_lowconf -> rf_patch_copy_mem_crc_flag_hard | confianza hard | Blob de parche CPE (M0). Callee indirecto (0xAD53-172) y flags del struct +83 requieren ROM del RF core.
RESOLVE 0x288 | sys_thunk_c4_loop_until_zero_lowconf -> sys_thunk_c4_loop_until_zero_hard | confianza hard | Blob de parche CPE (M0); gemela de 0x70 (global en RFC_DBELL 0x40041100). Requiere ROM del RF core.
RESOLVE 0x77A8 | hal_timer_open_start_oneshot_lowconf -> drv_watchdog_open_start | confianza media | Escribe WDT_LOCK=0x1ACCE551 (unlock), WDT_LOAD, y bits CTL (INTEN/RESEN vía bit-band) según params (resetMode/debugStall); marca objeto abierto bajo Hwi disable; Hwi_plug si hay callback. Es Watchdog_
RESOLVE 0x85B8 | power_clock_cb_osc_src_switch_wait_lowconf -> power_clock_cb_osc_src_switch_wait | confianza media | Callback Clock del driver Power: sondea OSC_SourceGet(4); al cambiar a fuente 2/3 escribe DDI_0_OSC (0x400CA000) y libera constraint 2; si no re-arma el Clock (1000/5000 µs según CCFG_MODE_CONF[23:22]
RESOLVE 0x89F8 | power_clock_cb_hf_osc_cal_restart_lowconf -> power_clock_cb_xosc_hf_startup_est_retry | confianza media | Callback Clock del driver Power bajo Hwi disable: reintenta power_xosc_hf_safe_switch_update_startup_est; si ok limpia flag y power_notify_clients(16); si no re-arma Clock a 50 ms. Semántica del notif
RESOLVE 0xDD20 | app_global_flag_set_ret1_lowconf -> app_clock_cb_bcn_search_abort_set | confianza media | Clock cb pone g_proto_bcn_search_abort=1
RESOLVE 0xDD14 | app_global_flag_clear_ret0_lowconf -> app_clock_cb_scan_done_clear | confianza media | Clock cb pone g_scan_done=0
RESOLVE 0xDCC8 | app_stub_ret0_d_lowconf -> app_stub_ret0_d | confianza alta | stub ret 0 sin xrefs
RESOLVE 0xDCBC | app_stub_ret0_e_lowconf -> app_stub_ret0_e | confianza alta | stub ret 0 sin xrefs
RESOLVE 0xDD88 | app_ctx_clear_field4_byte16_lowconf -> drv_adc_cc26xx_close | confianza media | slot de fxnTable ADC (0x9a8) antes de adc_open; limpia isOpen
RESOLVE 0xC65C | app_clock_cb_evt128_post_set_flag_lowconf -> app_clock_cb_slot_poll_post_suppress_epd | confianza media | evt 0x80 = app_slot_poll_post_event_8000; 0x20004121 suprime refresco EPD
RESOLVE 0xC2C8 | app_clock_cb_state_event_post_or_stop_lowconf -> app_clock_cb_cmd5a_mode_post_or_stop | confianza media | byte 0x20002C3C fijado por cmd 0x5A; modo 1 postea 0x1000 (evento sin handler)
RESOLVE 0xC62C | rf_swi_or_hwi_post_lowconf -> rf_kick_cpe_hwi_or_swi_fsm | confianza media | cb RF tabla 0x3768; condicion sin resolver
RESOLVE 0xD7E4 | app_call_optional_hook_if_flag_lowconf -> app_call_optional_hook_if_flag_hard | confianza hard | falta .cfg/fuentes TI-RTOS del modulo (tabla 0xae0)
RESOLVE 0xD988 | app_boot_thread_type_main_if_flag_lowconf -> app_boot_thread_type_main_if_flag_hard | confianza hard | falta fuente BIOS.c/config XDC (tabla 0x12ac)
RESOLVE 0xA5E4 | app_rx_slots_release_pkt_handle_lowconf -> app_gfxop05_slots_release_post_evt80 | confianza media | opcode 5 de app_gfx_buffer_exec_cmds (tabla 0x8ac)
RESOLVE 0xAAE4 | app_rx_cfg21_pkt_store_crc_lowconf -> app_gfxop08_cfg21_store_crc | confianza media | opcode 8 de app_gfx_buffer_exec_cmds; bloque 21 sin cerrar
RESOLVE 0xAA94 | app_clock_cb_rx_state_retry_event_post_lowconf -> app_clock_cb_post_rx_evt800_retry | confianza media | reintenta evt 0x800 hasta 4 veces
RESOLVE 0xBB5C | app_evt2048_post_sem_pin13_on_lowconf -> app_pin13_cb_post_rx_evt800_wake_sem | confianza media | cb de pin DIO13 (evt 0x800 = RX/SSI)
RESOLVE 0xAD60 | rf_listener_evt4_clock_stop_standby_lowconf -> rf_listener_evt4_clock_stop_standby_hard | confianza hard | falta RF.c / enum RF_ClientEvent / constraint 5 de PowerCC26XX.h
RESOLVE 0xA134 | power_rcosc_cal_wait_edge_lowconf -> power_rcosc_cal_wait_edge_then_fsm | confianza media | Busy-wait en bit1 de un registro AUX/AON segun estado de la FSM de calibracion RCOSC (2 / 3,6,9 / 4,7,10 / 12) y encadena power_rcosc_calibrate_fsm. Puntero en tabla 0xA1E0 usada por power_op_dispatch_by_sel (sel 3). Registros exactos sin confirmar.
RESOLVE 0x91CC | app_rx_params_pkt_copy_post_event_lowconf -> app_gfxop07_rx_params_copy_post_evt80 | confianza media | Opcode 7 de app_gfx_buffer_exec_cmds (tabla 0x8AC): lee 0x1E B, copia 0x14 B de parametros a word_20002AD6+4, si hay valor pendiente lo vuelca, Event_post(0x80) y aplica led params. Semantica de los parametros y de evt 0x80 sin cerrar.
RESOLVE 0x8E70 | app_cfg_pkt_store_validate_crc_lowconf -> app_gfxop10_aes_sel_store34_crc | confianza media | Opcode 10: paquete 0x25 B con marcadores 2/3 y CRC16-CCITT valido; copia 34 B a g_aes_key_sel+18, pone nibble alto=1 y persiste con app_aes_sel_record_store_flash. Contenido de los 34 B (claves AES?) sin confirmar.
RESOLVE 0x9C90 | app_cfg_pkt_store17b_validate_crc_lowconf -> app_gfxop11_aes_sel_store17_crc | confianza media | Opcode 11: paquete 0x14 B tipo 3 con CRC16-CCITT valido; copia 17 B a g_aes_key_sel+35 y persiste con app_aes_sel_record_store_flash. Semantica de los 17 B sin confirmar.
RESOLVE 0x8A7C | app_cfg_pkt_crc_verify_clear_a_lowconf -> app_gfxop12_aes_slotA_verify_clear | confianza media | Opcode 12: paquete 5 B; verifica CRC16 de 16 B en g_aes_key_sel+19 y CRC del propio paquete; si ambos ok borra 34 B (0xFE) en +18, limpia nibble alto de g_aes_key_sel y persiste. Variante A (+19).
RESOLVE 0x8AFC | app_cfg_pkt_crc_verify_clear_b_lowconf -> app_gfxop13_aes_slotB_verify_clear | confianza media | Opcode 13: igual que op12 pero con region +53 (variante B).
RESOLVE 0x8B7C | app_state_reset_defaults_and_post_events_lowconf -> app_gfxop16_reset_defaults_save_cfg | confianza media | Opcode 16: reinicia parametros LED por defecto, recarga bloques 21 y 18 con CRC retry, rellena buffers con 0xFE, 3x Event_post(0x20000 = guardar config) y reinicia clock. Parece reset de configuracion a defaults; sin confirmar que sea el factory reset (evt 0x20).

## 2026-10-23 — Cierre de cabos sueltos (evento 0x1000, códigos resp/status, huérfanos, estados FSM)

- **Evento 0x1000 → código muerto (alta).** Lo postea `app_clock_cb_cmd5a_mode_post_or_stop` (0xC2C8) si `g_clk_state_mode` (0x20002C3C, renombrado) == 1. Ese byte solo se escribe con 0 (`app_cfg_init_load_or_restore`, cmd 0x5A idx≠31) o 2 (cmd 0x5A idx=31). No hay alias por base+offset. El bucle de `app_main_task_fxn` no prueba el bit 12 (no hay `LSRS #13`). Feature retirada. Extra: bit 0x100 → `nullsub_7` y nadie lo postea.
- **resp_cmd (media-alta).** Respuesta: pkt[4]=resultado (0x40 OK / g_proto_status), pkt[5]=tipo. 10 = ACK del cmd 0xA0 (tipo 2) → `app_resp10_ack_26b`; 13 = ids de 8 slots tras cmd 0x40/sub13 (tipo 3) → `app_resp13_slot_ids_26b`; 14 = resultado de slot_match (tipo 5, status 5/14/25) → `app_resp14_slot_match_result_26b`. Mapa completo en el comentario de `app_resp_build_26b_by_cmd`.
- **Status (media).** Tabla completa en el comentario de `g_proto_status`. >150 transitorios.
- **0x5EE0 → `app_gfxop14_nfc_record_write_ssi` (0x5ED0, media-alta).** Cabecera PUSH.W estaba como DCD; entrada 14 de la tabla gfxop off_8AC.
- **0x1EB0A → `bim_ext_flash_open` (0x1EB08, alta).** Segmento FLASH, pero dentro del BIM (CCFG IMAGE_VALID_CONF=0x1E000). ExtFlash_open de TI; slot 0 de `g_bim_ext_flash_ops` (0x1F55C).
- **Estados 0,1,2,10,11,23 inalcanzables (alta).** Alcanzables: {3–9,12–22,24–36}. Corregido el comentario de `app_bcn_h40_wake_poll_delayed`: devuelve 12/4/36 (vía R2), no 7/3.

## 2026-10-23 — Fase C: BIM (Boot Image Manager, 0x1E000)

- Backup previo: `backups/flash_original.bin.i64.pre-faseC-*`.
- **Renombrado completo del BIM a `bim_*`** (~80 funciones; se mantienen `strncmp`, `__memcpy`, `SSIConfigSetExpClk`). Structs nuevos: `bim_ota_record_t` (19 B), `bim_flash_ops_t`, `bim_img_route_t`, aplicados en 0x1D600, 0x1F534/0x1F548, 0x1F55C/0x1F574.
- **Flujo (alta):** `bim_reset_handler` 0x1F264 → `bim_main` 0x1F294 → `bim_boot_decide_and_jump` 0x1E390 → `bim_jump_to_image` (0x0 app / 0xF000 fw test) o apply+SYSRESET.
- **Renombres clave:** `boot_oad_main`→`bim_boot_decide_and_jump`; `app_flash_signature_check_hard`→`bim_ota_record_load_is_pending` (NO es firma: carga el registro de 0x1D600 y mira el magic 0x66886688); `app_flash_marker_byte_is_0x40_hard`→`bim_factory_test_passed_marker` (0x1DA40, ninguna escritura desde la app); `app_select_ops_by_flag_and_call_hard`→`bim_image_route_select_open` (bit24 de 0x1FF66; la ruta ext siempre falla); `oad_image_validate_and_copy`→`bim_image_apply_pending`; `check_string_crc`→`bim_nv_page_rmw_crc_write`; `util_call_obj_fn_slot1`→`bim_jump_to_image`; `sys_halt_irq_disabled`→`bim_system_reset` (SYSRESET, no halt).
- **Corrección:** `setpin_EPD_POWER_ON_to_ON/OFF` → `bim_ext_flash_cs_deassert/assert` (DIO20 = CS de la flash SPI de LaunchPad). El DIO4 de `hal_ssi1_cmd80_write_buf` es SSI1 de la app (NFC), otro periférico.
- **OTA (alta):** staging en flash interna 0xF000–0x1CFFF; la app (0x4948) verifica MD5 sin clave + ids → registro → reset; el BIM copia con CRC16 y relectura. Ruta ext muerta. Sin autenticidad criptográfica; `dst`/`len` sin acotar en el BIM.
- **CCFG:** BL serie ROM habilitado (DIO15 activo bajo), DAP de la CPU habilitado, sin CCFG_PROT.
- **Marca:** "hanshow test" (0x1F524) → Hanshow.
- Comentarios añadidos en la app: 0x4948, 0x5818 (desbordamiento del índice de bloque más allá del staging), 0xD874, 0xC260.

## 2026-10-23 — F-01 (clave AES transporte) y F-03 (overflow índice OTA)

- **F-01 (0x9954 → `app_aes_block16_session_by_keysel`; 0x8AF8 → `app_aes_block16_ota_image`; 0x8C7C → `crypto_aes_op5_single_block`).** AES-128 motor CRYPTO. `g_aes_key_sel` (0x20004014) = [1B selector] + 4 slots de 17B ([1B param]+[16B clave]). Selector = nibble alto de key_sel[0] (0→+35, 2/4→+18, 3→+52, 1→+1); nibble bajo = flag modo. Sesión usa selector dinámico; imagen OTA usa slot_24 fijo. Claves NO constantes: provisionadas por RF (opcodes 10/11), NV 0x1DA00, cargadas por `app_cfg_load_verify_crc16`. Dump sin provisionar (0x1DA00=0xFF, RAM placeholder). Sin MAC/firma sobre el AES (solo CRC16 + MD5 sin clave). Bytes (placeholder) → `aes-keys.txt` (no IDB/.md). `off_99BC`→`g_aes_key_table_ptr`.
- **F-03 CONFIRMADO (severidad ALTA cond. clave).** `cb()` = `ProgramFlash(0xF000+20*(idx-1),20)` sin chequeo de rango. idx 14b, único límite idx≤6000 + bitmap init a 0xFF para 6000 (0x20001E34). Ventana OOB idx 2868..3072 → NV 0x1D000-0x1DFFF (sector 29, no protegido): pisa record OTA del BIM (0x1D600), claves AES (0x1DA00), marcador test, CRC de página. idx≥3073 → BIM protegido (falla). AND-only, pero sobre bytes 0xFF (device fresco) = escritura arbitraria → forja de record OTA del BIM (encadena F-02). Alcanzable solo tras AES+CRC (requiere clave transporte). Comentado en IDB (0x5818, 0xC74C, 0xB778, 0x20001E34). Corrige el límite previo (era ">=3277", correcto 3073).
- `security-findings.md`: F-03 reescrito, F-07 nuevo (esquema AES). IDB guardado.

## 2026-10-23 — Modo AES (ECB) confirmado desde la app

- `Crypto_Operations` (0x2EF0) despacha por `param->bEncrypt`: 0/1 CCM-enc, 2/3 CCM-dec, **4/5 CRYPTOAesEcb**, 6/7 CRYPTOAesCbc. No hay CTR. Prueba del modo sin tocar la ROM.
- `crypto_aes_op5` → `crypto_aes128_ecb_decrypt_block` (0x8C7C): bEncrypt=5 → `CRYPTOAesEcb(msgIn=Nonce=datos, msgOut=buf ceros, keyIndex, enc=(5==4)=false)` = ECB **descifra** 1 bloque 16 B. `crypto_aes_op4` → `crypto_aes128_ecb_encrypt_block` (0x8CFA): bEncrypt=4 = ECB cifra.
- Sin IV/nonce/contador/encadenamiento: cada bloque 16 B independiente, misma clave. Sesión (0x9954) y OTA imagen (0x8AF8) usan ECB-descifra; a3 en la de OTA = ejecutar/omitir, no dirección.
- `crypto_key_allocate(slot=key[0], key=key+1)`: el byte param es el índice de slot del keystore; carga clave 128 b.
- Implicación: ECB en imágenes e-paper repetitivas filtra patrones de 16 B; reordenado/repetición de bloques posible (sin MAC). security-findings.md F-07 actualizado; IDB guardado.

## 2026-10-23 — Camino NFC (frontend SPI, T4T, auth AES)

Entrada: `nfc_ndef_record_write` (0x5ED0, opcode gfx 14). Trazado completo del subsistema NFC.

**(1) Bus y pines — SSI1 (SPI), NO I2C.** 0 referencias a base I2C 0x40002000 en toda la app.
- SSI1 base 0x40008000, maestro, 4 MHz, 8 bits (`nfc_ssi1_master_init` 0x6E2C).
- Pines (IOC, `hal_ssi_pins_ioc_configure(0x40008000,16,5,-1,6)`): **MOSI/TX=DIO5, MISO/RX=DIO16, CLK=DIO6**. FSS no por HW → **CS por GPIO = DIO4** (software). SSI1 es exclusivo del NFC (EPD va por bit-bang DIO18/19).

**(2) Chip NFC — frontend/tag Type-4 por SPI.** Firma de comandos (CS=DIO4, MSB-first):
- Wake/select: `0xCE,0x55` (frame propio) — `nfc_wake_ce55`.
- Write mem (10-bit): `(0x40|A[9:8]),A[7:0],datos…` páginas de 16B — `nfc_mem_write_block`/`_paged` (addr 12..949).
- Read mem: `(0x60|A[9:8]),A[7:0]` + N bytes — `nfc_mem_read`.
- Write reg (nibble): `(0x0n),val` — `nfc_reg_write`; reg 4←0x55 = disparo TX; init reg 0x3B5←0xC0.
- Status/len: `nfc_reg_read_nibble` (cmd7 bit5=RX listo, cmd2&0x3F=len).
- FIFO TX: opcode `0x80` (`nfc_tx_fifo_write_cmd80`); FIFO RX: opcode `0xA0` (`nfc_rx_fifo_read_cmda0`).
- Identificación exacta de vendor NO concluyente desde el binario; firma documentada. Modelo = frontend NFC que entrega APDUs crudos al MCU y a la vez expone memoria/mapa de tag. [chip: confianza media; bus/protocolo: alta]

**(3) Qué se escribe.** Dos vías al mismo chip:
- `nfc_ndef_record_write` (opcode gfx 14): empaqueta un registro (dos campos len+datos, CRC16-CCITT) y lo escribe en memoria del tag desde addr 0xC → contenido NDEF que lee un móvil (URL / ID etiqueta / datos de producto; payload viene del stream gfx).
- `nfc_t4t_session_loop` (evt 0x800): emulación T4T ISO7816-4 por el MCU. SELECT(0xA4)/READ BINARY(0xB0)/UPDATE BINARY(0xD6), SW 0x9000/0x6A82. Sirve el fichero CC/NDEF y, para comandos propietarios, llama al dispatch AES.

**(4) Verificación de token AES-ECB.** `nfc_cmd_dispatch_aes_auth` (0x2980): challenge-response simétrico.
- Clave: `g_nfc_aes_key` @ **0x20004059** = [1B índice keystore]+[16B AES-128]. **Dedicada al NFC**, 5ª entrada contigua tras los 4 slots de `g_aes_key_sel` (0x20004014). Sin aprovisionar en el dump.
- cmd 2 = GET CHALLENGE (nonce 16B, estado→2); cmd 8 = VERIFY (AES-128-ECB(clave,nonce) == respuesta del lector → estado 1 AUTENTICADO); cmd 6 = READ/WRITE de datos/config del dispositivo SOLO autenticado, cifrando bloques de 16B; cmd 5 = identidad del tag (20B, `g_nfc_tag_identity` @0x200029EA); cmd 129..134 = relay a RF.
- **Protege:** canal privilegiado de lectura/escritura de datos y configuración del dispositivo vía NFC, tras poseer la clave AES del operador. Mismas primitivas que transporte/OTA. ECB sin nonce fresco en los datos → fuga de patrón y sin integridad/MAC (misma debilidad que el transporte).

IDB: renombrados 14 funciones `nfc_*` + 3 globales; comentarios de función añadidos; base guardada.

## 2026-10-23 — Relay NFC→RF y exposición de secretos por NFC

En `nfc_cmd_dispatch_aes_auth` (0x2980), rama cmd>8:
- **cmd 129/130/131/132/134** (idénticos): `app_pkt_build_cached_26b_seq_crc16(cmd, payload16)` +
  `app_rf_tx_retry_until_pkt9_ack`. **cmd 133 = no-op** (return 0); **cmd ≥135 = error SW**.
- El paquete RF es **tipo 0x70**: [0]=0x70, [1..4]=node-ID (cfg+14), [5]=seq, [6]=cfg byte,
  **[7]=subtipo=cmd NFC**, **[8..23]=payload de 16B controlado por NFC** (descifrado antes con la
  clave NFC), [24..25]=CRC16. **Sin cifrado de transporte** (sale en claro+CRC).
- TX vía `rf_tx_cached_pkt_26b` → `rf_set_phy_mode_freq_txpower` con los **globales de config
  ACTUAL**: canal/PHY/potencia/sync word **NO** son controlables desde NFC.

**Qué habilita el relay:** convertir la etiqueta en **emisor** de paquetes propietarios 0x70 con
subtipo ∈{129,130,131,132,134} y 16B de payload, con su **propio** node-ID y en la config RF
vigente. NO permite paquetes arbitrarios, NO spoofea otro nodo, NO cambia canal/PHY/potencia/sync.

**Precondición:** exige **estado autenticado NFC (ctx+2==1)**, que solo se alcanza tras VERIFY
(cmd 8). Sin VERIFY no hay relay. Lo gobierna la **clave NFC** `g_nfc_aes_key` (no la de transporte).

**Clave de transporte / config NO accesibles por NFC (resultado clave):** enumerados los 19 accesos
a `g_aes_key_sel` (0x20004014) — todos son del camino RF, de gestión de config NV, o de los gfx
opcodes 10-13 (store/clear de claves) que solo llegan por **RF**. El dispatch NFC solo toca
`0x20004059` (su clave dedicada). **cmd 6** lee/escribe la memoria del **chip NFC** (vía SSI1) +
GPRAM, **nunca** RAM/NV del MCU. ⇒ **No se puede extraer la clave de transporte solo con
NFC + clave NFC; hace falta JTAG/volcado físico (F-05).**

**Nonce del challenge:** el firmware **no usa el TRNG** (0 xrefs a `TRNGNumberGet`/`TRNGConfigure`
desde la app; el único RNG del dump es de la stack BLE, no usada). El reto se toma de un puntero de
contexto (ctx+8), no de un RNG → **no es aleatorio fresco por HW**; riesgo de replay/precomputo.
[bus/relay: alta; refresco exacto del nonce: media — confirmado que no hay RNG].

IDB: comentarios en call-sites 0x2C36/0x2C3A y en `nfc_cmd_dispatch_aes_auth`,
`app_pkt_build_cached_26b_seq_crc16`, `app_rf_tx_retry_until_pkt9_ack`; base guardada.

## 2026-10-23 — Análisis de vulnerabilidades (memoria en parsers) y clasificación

Revisión de los parsers de entrada (NFC APDU, RF proto, cmd 0x40 imagen, OTA) buscando bugs de
seguridad de memoria y clasificación por explotabilidad.

**Superficie RF = toda post-clave.** El descifrado de transporte (`app_aes_block16_session_by_keysel`)
y el de imagen OTA (`app_aes_block16_ota_image`) se aplican en `app_proto_state_machine` a los
paquetes de clase 0x20–0x3F ANTES del dispatch (test `type & ~0x1F == 0x20` @0x1486/0x1538). Los
beacons (tipo 0x20, `app_bcn_h20_slot_cmd`) por tanto llegan descifrados; su rama "CRC-only" opera
sobre texto ya descifrado → **no es pre-auth**. ⇒ F-01/F-02/F-03 y cualquier bug del intérprete gfx
/ cmd 0x40 exigen la **clave de transporte**.

**NUEVO — OOB pre-auth en el parser APDU NFC (`nfc_t4t_session_loop`):** P1/P2/Lc del lector sin
bounds check.
- **F-09 OOB READ** (READ BINARY 0xB0, fichero RAM, sitio TX **0x1D34**):
  `tx(v6 + (P1<<8) + P2 + 12, Lc)`, v6=0x20003C48. Lee SRAM arbitraria y la envía por NFC. Con
  **P1=3, P2=192** → `0x20004014 = g_aes_key_sel` (**clave de transporte**). SEVERIDAD ALTA:
  extracción de la clave por NFC **sin autenticar** → encadena con F-01. **Revoca** la afirmación de
  F-08 ("la clave de transporte no es accesible por NFC").
- **F-10 OOB WRITE** (UPDATE BINARY 0xD6, `memcpy` en **0x1BA8**):
  `memcpy(0x11000000 + (P1<<8) + P2, data, Lc)` en GPRAM (8KB). Corrupción de tabla de escaneo/CACHE
  o fault/reset (DoS). SP activo en SRAM (0x20004C00); `STACK_SPACE` de GPRAM sin refs → RCE no
  confirmada.
- Pre-auth: SELECT+READ/UPDATE son T4T estándar, no pasan por el challenge-response AES (conjunto de
  comandos propietario aparte). Gate: NFC habilitado en config (`*0x20002B95 ∈ {1,3}`).

**Clasificación (resumen):**
- *Explotables sin secreto:* **F-09** (clave de transporte por NFC, proximidad), **F-10** (DoS/corrupción NFC).
- *Explotables con secreto:* F-01/F-02/F-03 (clave de transporte, por RF); F-08 y relay/cmd6 (clave NFC).
- *Sólo físico/local:* F-05 (JTAG/ROM bootloader), F-04 (rollback).
- *Debilidades de diseño habilitadoras:* F-07 (ECB sin MAC), F-06 (código muerto).

IDB: comentarios VULN en 0x1BA8 y 0x1D34 y en la cabecera de `nfc_t4t_session_loop`; base guardada.
Docs: F-09/F-10 añadidos, F-08 corregido, modelo de amenaza actualizado en `security-findings.md`.

## 2026-10-23 — F-09 confirmada DINÁMICAMENTE (emulación Unicorn)

Harness `nfc_f09_poc.py` (Unicorn 2.1.4): mapea FLASH (0x0), ROM (0x10000000) y RAM (0x20000000)
reales; stubbea las hojas HW/RTOS (nfc_ssi1_master_init, nfc_rx_poll_read_pkt [inyector de APDU],
nfc_tx_fifo_write_cmd80 [captura], nfc_reg_write/mem_read/mem_write_paged, relojes, activación
ISO14443); memcpy___/check_bytes se ejecutan de verdad desde ROM/FLASH.

Escenario (sesión FRÍA, `a1[4]=0`, `g_nfc_session_ctx+2`=0, gate 0x20002B95=1, clave marcada
`TRANSPORTKEY_16!` en 0x20004014): inyectados `SELECT-app → SELECT-file1 → READ BINARY P1=3,P2=0xC0,
Lc=16`. La FSM camina 0→3→4 por sí sola y el **código real** en 0x1D34 computa `ptr=0x20004014` y
hace TX por el FIFO NFC de los 16 bytes = la clave. Resultado:
- `g_nfc_session_ctx+2` (flag auth) = 0 durante toda la sesión (0 escrituras).
- `nfc_cmd_dispatch_aes_auth` (único que pone el flag a 1 vía VERIFY) **nunca se ejecutó**.
- **Fuga confirmada pre-autenticación.**
- Control negativo: `READ P1=0,P2=0` → `ptr=0x20003C54` (zona del fichero), sin fuga → la causa es
  el offset `(P1<<8)+P2` del lector sin validar (missing bounds check), no la función en sí.

Confianza F-09 elevada a **ALTA** (reachability pre-auth ya no inferida, sino demostrada).
PoC reproducible en `nfc_f09_poc.py`.

## F-09 — confirmación de alcanzabilidad pre-auth sobre silicio (Proxmark)

Validación sobre unidad física vía Proxmark (ISO14443-4 / T=CL):
- Activación OK: ATQA 0x0044, SAK 0x20, ATS presente → tag Type-4 real.
- Primer `SELECT` (00 A4 ...) → `9000` **sin autenticación previa** → la máquina de estados
  APDU de `nfc_t4t_session_loop` (0x18C4) es **alcanzable pre-auth en hardware**. Resuelve la
  salvedad nº1 del PoC de emulación (que forzaba la transición de estado con el hook STATE3).
- El volcado efectivo de los 16 bytes de la clave de transporte NO se ejecuta/documenta: es el
  secreto directamente accionable (clave potencialmente de parque). Se reserva a demostración ante
  el fabricante bajo divulgación coordinada; si se vuelca para registro propio, va sólo a aes-keys.txt.

Docs actualizados: security-findings.md (F-09: bullets "Confirmación sobre silicio" + Confianza),
psirt-notification-draft.md (V-8: párrafo "Confirmado también sobre silicio").
El script de emulación nfc_f09_poc.py se deja intacto; no se crea versión-extractor para Proxmark
(material accionable).

## Anexo PSIRT — guion de demostración para el fabricante
Creado psirt-demo-guion.md: runbook de demostración controlada bajo divulgación coordinada.
4 pasos encadenados (emulación → alcanzabilidad pre-auth en silicio → recuperación de clave ante el
fabricante → firmware por RF opcional), condiciones de manejo del secreto, evidencia, y criterios de
verificación del parche (F-09/V-8, F-10/V-9, V-1/F-01). No incluye valor de clave, imagen modificada
ni extractor automatizado — esos solo se muestran en vivo al fabricante.

## PoC F-01/V-1 — OTA sin firma por emulacion (ota_f01_poc.py)
Creado ota_f01_poc.py: arnes Unicorn que ejecuta el codigo real
app_ota_image_verify_and_reset (0x4948) sobre el dump NO aprovisionado con una
clave AES FICTICIA (00112233...eeff). Resultados verificados:
 - Imagen valida (formato staging 0xF000: MD5[16]|pad2|flag|type|N|ids|meta14|payload)
   -> ACEPTADA: registro bim_ota_record_t en RAM 0x20002B70 con magic 0x66886688,
   src=0xF027 (=0xF023+4N, N=1), dst=0, len=64. app_flash_1D000_write + reset stubbeados.
 - Payload tampeado con MD5 viejo -> RECHAZADA (hal_flash_erase_image_region).
 - Payload alterado + MD5 recomputado (hash SIN clave) -> ACEPTADA de nuevo.
Conclusion: aceptacion = clave de transporte + MD5 (integridad), SIN firma/autenticidad.
Id de nodo exigido leido de RAM 0x20002C24 (off_4A78[0]) = 0060b352.
MD5 corre de verdad en flash (ptrs 0xe160/68/78, scratch GPRAM 0x11000000); CRC16 solo
para el registro (lo valida el BIM, no emulado aqui).
No desplegable: clave ficticia + dump sin aprovisionar; el lado AES es ilustrativo.

## PoC pipeline de display — "Hola mundo" (epd_hola_mundo_poc.py)
Creado epd_hola_mundo_poc.py: valida el formato de slot EPD con datos reales y
renderiza contenido "Hola mundo" al formato nativo del panel.
Formato confirmado (SSD1675B, g_epd_default_res_table): 122x250, 1 bpp, 16 B/fila,
plano BW 4000 B; bit 1=blanco, 0=negro, MSB-first; slot = [6B hdr][plano].
 - Slot0 real (0xF000, type=1 BW) decodificado -> etiqueta real legible (producto,
   codigo de barras, precio) => formato validado con datos del dump. PNG: real_slot0.png
 - "Hola mundo" renderizado a pantalla completa (DejaVuSans-Bold 62px, 2 lineas),
   empaquetado al plano y round-trip decodificado OK. PNGs: hola_mundo_preview.png,
   hola_mundo_roundtrip.png; slot: hola_mundo_slot.bin (4006 B).
 - crc16_ccitt real (0xCA4C) emulada = coincide con impl Python; el crc guardado en el
   slot cubre el payload RX (no el plano), no reproducido (no se pasa por via RF).
LIMITE: genera CONTENIDO de display y lo visualiza; NO cifra con clave, NO empaqueta en
sesion RF 0x40/opcodes gfx, NO entrega. No desplegable contra hardware real; el cambio
en ESL real (clave real + entrega RF) queda para demo controlada ante el fabricante.

## §12.6 — camino de entrega end-to-end EPD + veredicto NFC
Documentado §12.6 en firmware-architecture.md: flujo completo radio->panel (6 etapas:
enganche RF -> puerta AES estado17 -> chunks cmd0x40 -> interprete gfx opcode3/15 ->
slot flash 0xF000 -> refresco evt0x8000/SSD1675B), con nota no-provisionado (clave 0xFF
por defecto, sin firma).
§12.6.1: verificado que NO hay otro camino de actualizacion de imagen.
 - nv_image_slot_store_new <- solo gfx opcode table <- app_gfx_buffer_exec_cmds <-
   solo evt 0x40 (RF). app_epd_show_selected_image <- solo evt 0x8000.
 - Ninguna funcion nfc_* postea eventos (0x40/0x8000) ni llama store/interprete/refresco
   (grafo de callers de Event_post thunk 0xdf50: ningun nfc_*).
 - UPDATE BINARY NFC (F-10) escribe en GPRAM 0x11000000, no en slots flash 0xF000.
 - gfx opcode 14 (nfc_ndef_record_write) es salida (NDEF->tag); dispatch NFC 129-134 solo
   relaya a RF (tipo 0x70). => NFC NO puede cambiar la pantalla.
 - Unico atajo local: boton DIO21 conmuta entre slots ya guardados (no inyecta contenido).

## security-findings.md — acotacion de alcance F-10
Anadida bullet "Alcance (acotacion verificada)" a F-10: superficie de actualizacion de
pantalla EPD es exclusivamente RF (clase 0x40 -> gfx -> slot -> refresco); NFC no es vector
de display (UPDATE BINARY va a GPRAM 0x11000000, no a slots flash 0xF000; ninguna nfc_*
postea 0x40/0x8000). F-10 queda como corrupcion/DoS de GPRAM. Ref a §12.6.1.

## PoC educativa entrega de imagen EPD (epd_delivery_poc.py)
Creado epd_delivery_poc.py: recorre el proceso §12.6 sobre dump NO provisionado con
clave AES IMAGINARIA, en Unicorn.
 - [transporte] AES-128-ECB clave imaginaria (modela el CRYPTO HW, no emulable) -> descifrado.
 - [CRC real] crc16_ccitt (0xCA4C) ejecutado del firmware sobre el plano.
 - [puerta real] epd_image_load_xor_verify_crc (0x47FC) en Unicorn:
   HALLAZGO: EPD_Screen_config.EPD_type==2 (panel rojo, 0x200000C8+7=0x02). Para imagen
   COMPLETA (modo 0) el fw GUARDA el CRC en vez de compararlo -> acepta cualquier plano;
   no hay rechazo por CRC en imagen completa type-2. La rama de verificacion (compara
   hdr[11]) solo actua en deltas o type-1 (ilustrado forzando EPD_type=1: acepta CRC ok,
   rechaza CRC alterado). Unico cerrojo real de imagen completa = clave transporte + framing; SIN firma.
 - [slot] ensamblado [6B hdr][plano] (layout nv_image_slot_store_new, EPD_type1: hdr6B) y
   decodificado a PNG -> "Hola mundo" legible (delivery_result.png).
Formato cabecera gfx opcode-3 (19B) anclado: [0]=op3 [5]=slot [7]=mode/gzip [9]=delta
[11:13]=crc16 plano [13:17]=len [17:19]=crc gzip. Orientacion de empaquetado = flip+rot(-90)
(convencion barrido X del panel, consistente con decode flip(rot90) validado en slot0).
No desplegable: clave imaginaria, dump sin aprovisionar, sin framing/TX RF.

## PoC educativa comandos RF (rf_commands_poc.py)
Creado rf_commands_poc.py: referencia dinamica del espacio de comandos RF, ejecutando
en Unicorn los clasificadores reales (app_bcn_type_to_handler_idx 0xB12A,
app_cmd_type_to_handler_idx 0xB7B8, app_image_blk_type_to_handler_idx 0xDB0C) sobre el
dump no provisionado.
Rutas verificadas (clase = pkt[0]&0xE0):
 BEACON(6B, claro): 0x00->6 timing, 0x20->0 slot, 0x40->1 wake/poll, 0x60->2 poll-now,
   0x80->3 nop, 0xA0->7 scan, 0xC0->4 ota-wake, 0xE0->5 nop.
 SESION(26B): 0x00->9 cfg/canal, 0x20->12 bloque OTA, 0x40->11/13/14 (imagen EPD/fin/slot),
   0x60->15 query, 0x80->17 params, 0xA0->10 msg, 0xC0/0xE0->18 fallback.
   AES salvo clases 0x60/0x80/0xE0 (claro) [FSM estado 17]. 0x40 subtipo por pkt[0]&0x1F,pkt[3]&0xF.
 BLOQUE OTA(estado 20): solo 0x20->16 (app_cmd_h20_image_block_store).
Plantillas de trama anotadas (beacon/params/imagen EPD/OTA), clases AES con clave imaginaria.
No transmisible: sin handshake/timing RF, sin CRC/subtipos reales, clave imaginaria, dump sin aprovisionar.

## rf_commands_poc.py — seccion E (gate de clave) + POCS-README.md
Anadida seccion E a rf_commands_poc.py: demuestra el gate de clave combinando AES Python
(clave correcta vs incorrecta) con crc16_ccitt REAL (0xCA4C): clave correcta -> CRC cuadra
-> ACEPTA; clave incorrecta -> basura -> CRC falla -> RECHAZA (status 102). Honesto sobre
que el AES de sesion usa el CRYPTO HW no emulable (se modela en Python).
Creado POCS-README.md: consolida los 5 scripts educativos (nfc_f09, ota_f01, epd_hola_mundo,
epd_delivery, rf_commands) con alcance/limites, entorno, tabla resumen, nota AES=CRYPTO HW,
y la clave transversal (unico cerrojo = clave transporte, sin firma; 0xFF en no-provisionado).

## PoC camino RF->EPD por la FSM real (rf_to_epd_poc.py)
Creado rf_to_epd_poc.py: cubre el tramo frontal que faltaba (recepcion RF por la maquina
de estados REAL hasta disparar la actualizacion de imagen), emulado en Unicorn.
 FASE 1: dribla app_proto_state_machine (0x1330) desde estado 17 con una trama de sesion
   clase 0x40. Stubs: rf_rx_session_pkt_26b (inyecta trama), app_mode_combo_validate_hard,
   app_aes_block16_session_by_keysel (exito; CRYPTO HW no emulable, modela descifrado con
   clave imaginaria), app_proto_block_validate_crc. REAL: la FSM + app_cmd_type_to_handler_idx
   clasifican clase 0x40 -> handler_idx=11 y la FSM despacha g_proto_handler_table[11]
   (app_cmd_h40_data_chunk_store) en estado 18 -> evento 0x40. Cuerpo de h40 stubbeado
   (acumulacion NV con estado fragil).
 FASE 2: evt 0x40 -> crc16_ccitt REAL + epd_image_load_xor_verify_crc REAL (acepta) -> slot
   -> PNG "Hola mundo" (rf_to_epd_result.png).
proto_ctx_t: handler_idx+0,last+1,prev+2,state+3,next+4; g_proto_ctx=0x20002C0B.
off_1620 (key sel en gate AES) = 0x20004014 (clave de transporte). No desplegable.

## F-11 / V-10 — suplantacion de imagen/precio por RF (redactado)
Anadido F-11 a security-findings.md y V-10 al PSIRT: la imagen de pantalla se actualiza por
sesion RF clase 0x40 SIN firma; unico requisito = clave de transporte. Ademas, en EPD_type=2
una imagen COMPLETA ni se compara por CRC (el fw lo guarda). Impacto: suplantacion de precio/
contenido por RF sin reinicio ni firmware; cadena F-09 -> clave -> F-11 = desinformacion de
precio a escala. Severidad Alta (critica en cadena). Confirmado por rf_to_epd_poc.py (FSM real
-> handler 11) y epd_delivery_poc.py (puerta real acepta imagen completa sin comparar CRC).
Actualizados: findings (F-11 + modelo de amenaza atacante RF), PSIRT (V-10 + caja resumen §1
cadena V-8->V-10 + recomendacion §5 autenticidad en via de imagen). Ubicaciones: §12.6.

## Cierre de flecos RE (CLAUDE.md) + PDF del PSIRT
- PSIRT: generado psirt-notification-draft.pdf (7 pag., incluye V-10 y recomendacion de
  autenticidad en la via de imagen). Renderizado con fpdf2 + fuente DejaVu (Unicode).
- _lowconf/_maybe: 0 pendientes (pool convergido; 31 _hard irresolubles). Fleco cerrado.
- g_proto_status: resueltos y anotados 3=fallo interprete gfx (opcode invalido),
  10=BUSY panel EPD no bajo, 16=fallo carga/escritura config NV (CRC; writers app_evt_40,
  run_from_event, button, cmd_0xC0), 28=magic panel no coincide. Tambien recogidos 2/26/27/102.
- bim_strap_dio2_read (0x1EF5C): strap GPIO activo-bajo, IOCFG2=IE|PULL_UP, DIN bit2 (&4),
  restaura IOCFG2. 1=suelto->arranque normal; 0=jig de fabrica->test/recovery. Confianza ALTA.
- rfc_CMD_BLE5_RADIO_SETUP_t: anadido al til (struct rfc_CMD_BLE5_RADIO_SETUP_s + typedef,
  size 0x24). Campos bitfield (startTrigger/condition/defaultPhy/config) como enteros del tamano
  correcto. No hay instancia estatica en flash (comando construido en RAM por el driver RF).
IDB guardado y cerrado.

## Identificacion de structs anonimas del til (nombre hash) -> SDK BLE
Analizadas dos structs con nombre hash que importo la libreria de tipos BLE:
- $4B6F784409D0CECE2CC48E3F25E264CA (0x1c): = smSecurityInfo_t del stack BLE de TI
  (SM / info de cifrado): ltk[16], div(u16), rand[8], keySize(u8). Confirmado contra la
  doc doxygen del SDK 1.00.00.22 (structsm_security_info__t). smSecurityInfo_t ya existe como
  tipo nombrado en la libreria BLE adjunta; el hash es una copia anonima redundante del import.
- $4AAD50F31BAECE70F9D36877EC4A4342 (0xc): struct de datos L2CAP = superset de l2capPacket_t
  (CID,pPayload,len) + enrutado (taskId, connHandle). No hay typedef publico exacto en el SDK
  (es struct privada del stack en ROM). Creado tipo local coherente l2capDataReq_t (0xc):
  CID(u16)@0, taskId(u8)@2, pPayload(u8*)@4, len(u16)@8, connHandle(u16)@0xA.
NOTA: los nombres hash son tipos de ordinal 0 (libreria adjunta), NO borrables/renombrables
desde el IDB. Se anaden tipos locales con nombre coherente para uso. Estos tipos BLE son
imports NO usados por el firmware (que no lleva stack BLE). IDB guardado.

## Barrido de structs hash del til (RF driver + resto) + confirmacion chip NFC
Renombradas in situ (tipos locales numerados) las 7 structs/enums con nombre hash:
- #573 $ACC6... -> u128_block_t (union {u32[4]; u8[16]}; bloque de 128b / AES).
- #619 $FM11NC08_Command -> FM11NC08_Command (enum). ***HALLAZGO: chip NFC = Fudan FM11NC08***
  WRITE_REG=0x00, READ_REG=0x20, WRITE_EEPROM=0x40, READ_EEPROM=0x60, EE_WRITE_ENABLE=0xCE
  -> casan EXACTO con la firma de bus reverseada (wake 0xCE, write 0x40, read 0x60). Sube el
  part number de confianza media a ALTA. Docs §13.2 y CLAUDE.md actualizados.
- #829 $F785... -> RTOS_SemClock_Params_u (union {Semaphore_Params; Clock_Params}; local).
- #832 $23E7... -> RF_powerDurCalc_t (tipo de powerDurCalc en RFCC26XX_multiMode.c:
  nRtc1/nRtc2/activeTimeInUs/errTolValInUs).
- #833 $EC8E...::$8BDF... -> RF_preemptCmd_t (sub-struct preemptCmd de RF_Sch).
- #834 $EC8E... -> RF_Sch_Obj_t (tipo del objeto estatico RF_Sch, scheduler multimodo del driver
  RF; su campo preemptCmd ahora es RF_preemptCmd_t).
- #866 $5EB6... -> dataQueue_t (rf_mailbox.h: {uint8_t *pCurrEntry; uint8_t *pLastEntry;}).
Identificaciones confirmadas contra el SDK 1.00.00.22 (RFCC26XX_multiMode.c, rf_mailbox.h).
0 structs hash numeradas restantes. Las 2 de la libreria BLE (ord 0: smSecurityInfo_t dup y
l2cap) no son renombrables desde el IDB. IDB guardado.

## Aplicacion de structs del SDK en flash (mejora de lectura)
- Comprobado que NO hay structs rfc_CMD_* estaticas en flash: los commandNo hallados en datos
  (0x0802@0xA90, 0x080A@0x718, 0x1801@0x3C4...) son coincidencias en tablas (mascaras 01 02 04
  08.., patrones) o codigo Thumb, sin xrefs como comando. Los comandos RF se construyen en RAM /
  vienen de los parches CPE. No se aplica nada ahi (evita tipado erroneo).
- APLICADO: struct CCFG del SDK en 0x1FFA8 (ccfg_t, 0x58 B, 22 x u32), nombrada g_ccfg.
  Verificado contra valores conocidos: BL_CONFIG@0x1FFD8=0xC5FE0FC5, TAP_DAP_0@0x1FFE4=0xFFC500C5,
  IMAGE_VALID_CONF@0x1FFEC=0x0001E000 (->BIM), CCFG_PROT_*=0xFFFFFFFF. Comentario de seguridad (F-05)
  en g_ccfg. Ahora los campos criticos de arranque/depuracion se leen simbolicamente en flash.
- APLICADO: enum FM11NC08_Command al opcode 0xCE de nfc_wake_ce55 (0xD4C4) ->
  MOVS R0, #FM11NC08_CMD_EE_WRITE_ENABLE. (Los otros opcodes 0x40/0x60 van combinados con la
  direccion, no como inmediato simple; no se marcan.)
IDB guardado.

## 2026-11-13 · Evidencia física del PCB (foto dos caras)
Fuente: placa_hanshow_dos_caras.xcf → pcb_front.png / pcb_back.png.
Confirmaciones sobre silicio (no contradicen nada del firmware):
- Placa HS_EL5102_9M_51_00, date 1843. MCU VQFN-48 = CC2640R2F + XTAL 24.00 MHz.
- NFC = FM11NC08S (SOIC-8, lote 818J0G), SPI → confirma §13.
- Panel EPD flex HINK-E0213A10 (2.13", clase SSD1675) → confirma 122×250 de EPD_Screen_config.
- Conector EPD silk (CS/DC/CK/SDA/RST/BUSY/BS1 + GDR/VGL/VGH/VSH/VSL/VCOM/PREVGH/PREVGL/EPD/VDD/GND)
  casa 1:1 con BUS 2 del firmware; BS1 rotulado confirma "BS1=0 → SPI 4 hilos".
- F-05: cabecera de test POBLADA 2×4 (TEST/RXD/TMS/VCC · TXD/TCK/NRST/GND) → JTAG/SWD + UART + TEST
  físicamente expuestos. UART (RXD/TXD) es nueva vs pinout deducido (DIO no legible en foto).
Comentarios aplicados en IDB (solo comentarios): g_ccfg (0x1FFA8, +evidencia F-05),
_EPD_Screen_config_ (0x200000C8, panel P/N), nfc_wake_ce55 (0xD4B8, chip confirmado). Guardado.
Docs: firmware-architecture.md §14.1 (nueva), security-findings.md F-05, README.md inventario.

## 2026-11-13 · ¿UART configurada por el firmware? → NO (solo bootloader ROM)
Pregunta: los pads RXD/TXD de la cabecera de debug, ¿los configura la app en algún DIO?
Búsqueda en IDB (flash 0..0x20000):
- Registros UART0_* (0x40001000): 0 xrefs desde flash. Literal base 0x40001000: no aparece.
- PRCM_UARTCLKGR (0x4008206c): 0 literales en flash. PRCMPeripheralRunEnable: 6 callers →
  GPIO(0x500 x3), SSI0(0x100, BIM), SSI1(0x101, NFC), +1 dinámico = crypto_open (CRYPTO). Nunca UART0(0x200).
- Power deps (PowerCC26XX resource id) solicitados: 9=GPIO, 14=XOSC_HF, 17=DOMAIN_RFCORE,
  11=CRYPTO (vía crypto_open @0x6338). Nunca 6=UART0.
- Rutinas UART de la ROM (UARTAutoBaud/SelectUART/UARTConfig/Send/Receive @0x1000xxxx): 0 callers desde flash.
Conclusión: la app NO levanta UART. Los RXD/TXD de la cabecera = UART del bootloader serie de la ROM,
accesible por el pin TEST/backdoor DIO15 (superficie de F-05). Anotado en §14.1 (se corrige la nota
previa de "DIO no legible": no es ilegible, es inexistente en la app). Sin cambios en el IDB.

## 2026-11-13 · LEDs de estado: confirmados ×3 por foto del PCB
Pregunta: las trazas MCU→LED de la foto, ¿están en docs y firmware?
- Firmware: app_led_set_three_on enciende 3 LEDs en DIO0/DIO1/DIO14 (GPIO DOUT). Caller: LED task
  (app_led_task_pattern_loop @0xC71C) y hal_flash_erase_sector_led_indicated. Confianza media.
- Foto (cara frontal): 3 footprints SMD de LED en columna, cada uno con traza dedicada desde el MCU
  (las 3 líneas rojas del .xcf). Confirma cuenta ×3 y que son GPIOs individuales. Polaridad no
  determinable por foto (común a VDD o GND no legible). GPO0/GPO1 = pads de test, NO LEDs.
- Docs: §14 subía de "baja conf." a "conf. media; ×3 confirmado en PCB"; §14.1 añade el párrafo de LEDs.
Sin cambios en IDB (ya estaba nombrado/comentado).

## 2026-11-13 · Polaridad de los LEDs resuelta por foto (seguimiento del cobre)
Traza del común: los 3 pads derechos de los LEDs → 1 resistencia serie común → plano de cobre con
via-stitching (= GND; el pulsador contiguo también ancla a ese plano). Común a GND ⇒ común-cátodo ⇒
activo-ALTO. Coincide con el firmware (app_led_set_three_on @0xCE5C escribe DOUT=1=ON).
Confianza media-alta (plano GND inferido del via-stitching, sin medida de continuidad ni capas internas).
IDB: comentario de app_led_set_three_on actualizado ("POLARIDAD RESUELTA..."); guardado.
Docs: §14 y §14.1 actualizadas (de "polaridad sin confirmar" a "activo-alto, común a GND").

## 2026-11-13 · Barrido de tipos anónimos del driver RF → convergido (0 pendientes)
Escaneo del til (901 ordinales): 0 nombres hash top-level ($...), 0 patrones auto de IDA
(tag_/struct_N/anon/sufijo _N/hex puro), 0 structs RF_/rfc_/radio con nombre no descriptivo.
Las 52 estructuras RF ya tienen nombre canónico del SDK (RF_Params/RF_Object/rfc_CMD_*/rfc_radioOp_t
+ los 7 renombrados previamente). Restos con aspecto hash = miembros anidados de structs de
registros driverlib (tFCFG1::$.../tCCFG::$...) y helpers XDC/SYSBIOS (__TA_/__ARRAY1_): NO son del
driver RF, no se tocan. Pool de tipos RF convergido. Sin cambios en el IDB.

## 2026-11-13 · PoC educativa de transmisión RF con HackRF (rf_hackrf_tx_poc.py)
Nueva PoC (SDR, no emulación): construye la trama de la ESL y la sintetiza a 2-FSK IQ para HackRF.
- App (CONFIRMADO del fw): beacon 6B en claro / sesión 26B; clase=pkt[0]&0xE0; claro={0x60,0x80,0xE0};
  CRC16-XMODEM (= crc16_ccitt @0xCA4C, seed 0, poly 0x1021 MSB); AES-128-ECB; freq=2400+canal/2 MHz;
  2-FSK dev 186 kHz, 100/500 kbaud. Clasificadores reales ya documentados en rf_commands_poc.py.
- PHY (NO recuperable del dump estático; marcado VERIFICAR): preámbulo len/patrón, VALOR sync word
  (de g_node_radio_ids en RAM, bswap), whitening PN9 on/off, CRC HW del radio. Valores por defecto
  GenFSK CC26xx + sync placeholder; a confirmar con captura SDR del intercambio real.
- Seguridad: no transmite por defecto (escribe .c8 + imprime hackrf_transfer); --transmit pide
  confirmación. Clave por defecto 0xFF (sin aprovisionar) -> solo habla con etiqueta de lab de esa
  clave. Emitir = responsabilidad del usuario. Probado en modo beacon (0x60) y sesión (0x40, AES): OK.
Docs: POCS-README.md (fila + descripción + nota de alcance + numpy en deps). Sin cambios en IDB.

## 2026-11-13 — PoC RX con HackRF (rf_hackrf_rx_poc.py), compañero del TX
- Objetivo: cerrar el ciclo del TX PoC — recuperar de una CAPTURA REAL los 4 parámetros de capa
  física marcados [VERIFICAR] en rf_hackrf_tx_poc.py (preámbulo, valor de sync word, whitening PN9,
  CRC HW + orden de bits), que no son recuperables del dump estático (el fw los arma en RAM).
- Subcomandos: `capture` (hackrf_transfer -r, escucha pasiva), `analyze` (.c8 -> discriminador FM ->
  barrido de fase de símbolo -> desde el preámbulo prueba {offset, sync 16/32b, MSB/LSB, whitening
  on/off, init CRC} y valida por CRC16-XMODEM), `selftest` (round-trip con el TX sin hardware).
- Implementación numpy puro (sin scipy): FM = angle(x[n]*conj(x[n-1])); power_gate con margen para
  no comerse el flanco (si no, se pierde el último byte=CRC); CRC como validador fuerte de alineación.
- Depuración (3 bugs hasta pasar selftest): (1) timing de símbolo -> barrido de fase 0..sps-1;
  (2) power_gate a 0.25 recortaba ~1 símbolo por lado y truncaba el CRC -> bajado a 0.12 + margen
  3*sps; (3) comparación naïve de bits daba falso ~50% por deslizamiento de 1 símbolo (artefacto de
  medida, no del demod). El demod sobre IQ limpio daba 0 errores desde el principio.
- Verificado: selftest recupera preámbulo 4B, sync 0x930B51DE, whitening=True, init=0xFFFF, MSB.
  analyze end-to-end OK en beacon (100k, trama 8B) y sesión (500k, trama 28B) desde .c8.
- Honestidad: el selftest valida la MECÁNICA (demod+inferencia) sobre IQ sintético del propio TX,
  no los valores reales; estos salen de `analyze` sobre captura real (aquí no hay placa HackRF).
  RX es pasivo; no toca claves (cuerpo de sesión sigue AES-ECB). Sin cambios en IDB.
Docs: POCS-README.md (fila + descripción + nota) y README.md (inventario: 6->8 PoCs).

## 2026-11-13 — Encuadre de imagen reversado a byte + rf_to_epd_poc.py actualizado
- Reversado a nivel de byte el camino de entrega de imagen (sin inventar framing):
  * app_cmd_h40_data_chunk_store (0x3CAC): trama 26B: [0]=0x40|subtipo(!=0), [1..2]=uint16 LE
    (flag=idx>>14 {0 interm.,3 ultimo}, index=idx&0x3FFF 1-based 1..6000 -> buffer off 20*(idx-1)),
    [3]=hueco, [4..24)=20B datos, [24..26)=cola. flag==3 guarda total en word_20002C1A.
    util_is_zero_or_three no toca R2 -> v3==flag (no hay byte de modo aparte).
  * FSM 0x1556 + check_crcs 0xB52E: dst@SP+0x8, AES block@SP+0x10 => SOLO [8..24) cifrado
    (1 bloque AES-128-ECB, app_aes_block16_session_by_keysel descifra in-place); [0..8)/[24..26) claro.
    CRC: crc16(0,frame,24) continuado sobre salt4 = g_node_radio_ids+7 (0x200029EF; dump: 81 09 66 00,
    identidad de nodo, NO clave). CRC LE en [24..26).
  * gfx: app_gfx_buffer_exec_cmds (0x813C) stream de opcodes; tabla g_gfx_opcode_table[3]=
    app_img_single_rx_store_to_nv (0x414C), [15]=chunked (0x2C7C). Record op3: cab 19B
    ([0]=3,[1..5)=len+14,[5]=slot,[7]=flags bit4 gzip|modo,[13..17)=len,[11..13)/[17..19)=CRC), + plano,
    + opcode 0x76 (devuelve 0 -> fin limpio del interprete). Dim del panel (122x250 -> 4000B/plano);
    epd_image_load (0x47FC): EPD_type==2 && modo0 => CRC se GUARDA, no se compara.
- IDB: comentarios en 0x3CAC (layout trama) y 0x1556 (ventana AES + CRC salado). Guardado.
- Docs: firmware-architecture.md §12.5 (layout chunk) y §12.6 (encuadre sesion on-air).
- rf_to_epd_poc.py: añadidos build_chunk_frame / chunkify / build_gfx_opcode3_buffer con el framing
  real; FASE1 inyecta trama byte-exacta (idx1/flag3, CRC salado 0x96B0), FASE2 muestra 202 chunks de
  20B y reensamblado idéntico. Sigue en EMULACION, sin modular/transmitir (análisis, no emisión).
  NOTA: no se creó el generador TX transmitible (rf_hackrf_epd_tx_poc.py): descartado por ser el
  artefacto más directamente accionable; el PoC emulado demuestra lo mismo end-to-end.

## 2026-11-15 — opcode 15 (chunked image) reversado: intérprete gfx cerrado
- app_img_chunked_rx_store_to_nv (0x2C7C) = variante multi-chunk de opcode 3. Misma cabecera RX 19B
  (gfx_buffer_write_clamped a2,&hdr,0x13) pero distinto uso de campos:
  [0]=15, [1..5)=v24 (avance=v24+5), [5]=slot, [6]=slot_id, [7]=flags(nibble bajo=modo),
  [11..13)=v28 total esperado, [17]=v29=NUM sub-chunks, [18]=v30=mult de offset.
- Tras la cabecera, v29 sub-chunks; cada uno [sub-cab 10B][datos]:
  sub-cab = [0..4)=len(u32), [4..6)=crc16(u16), [6..10)=v33(i32; bit signo=gzip, magnitud=len comprimido).
  Datos en v6+10; raw si v33>=0, si no gzip_decompress. CRC16 SE VERIFICA por chunk
  (crc16_ccitt(0,datos,len)!=crc16 -> status=27). Carga en offset de imagen (i*v30)<<9 vía
  epd_image_chunk_load_xor_crc + nv_image_slot_write_chunk. Al cierre compara v28 con v5[10*a1+2].
- Distinción de seguridad: el chunked (15) comprueba integridad por chunk; el single/full (3) en
  panel type-2/modo0 guarda el CRC sin compararlo -> la laguna "ni CRC" de F-11 es específica del
  opcode 3. Ninguno tiene firma/MAC (autenticidad = solo clave de transporte).
- IDB: comentario en 0x2C7C. Guardado. Con esto el intérprete g_gfx_opcode_table queda 100% cubierto
  (opcodes 3,5,7,8,10-17 nombrados; 15 era el último hueco de detalle).
- Docs: firmware-architecture.md §12.5 (tabla de cabecera 19B por opcode 3 vs 15) y F-11 refinado.
