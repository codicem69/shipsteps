# encoding: utf-8

class Table(object):
    def config_db(self,pkg):
        tbl=pkg.table('cargo_unl_load', pkey='id', name_long='!![en]Cargo unloding/loading', 
                        name_plural='!![en]Cargoes unloding/loading',caption_field='cargo_arr')
        self.sysFields(tbl)

        tbl.column('arrival_id',size='22', name_long='arrival_id'
                    ).relation('arrival.id', relation_name='cargo_lu_arr', mode='foreignkey', onDelete='cascade',onDuplicate=False)
        tbl.column('bln', size=':20', name_short='BL no.')
        tbl.column('bl_date', dtype='D', name_short='!![en]B/L date')
        tbl.column('shipper_id',size='22', name_long='!![en]Shippers'
                    ).relation('ship_rec.id', relation_name='cargo_lu_ship', mode='foreignkey', onDelete='raise')
        tbl.column('receiver_id',size='22', name_long='!![en]Receivers'
                    ).relation('ship_rec.id', relation_name='cargo_lu_rec', mode='foreignkey', onDelete='raise')
        tbl.column('charterers_id',size='22', name_long='!![en]Charterers'
                    ).relation('charterers.id', relation_name='chart_cargo', mode='foreignkey', onDelete='raise')
        tbl.column('quantity', dtype='N', size='10,3', name_short='!![en]Quantity', format='#,###.000')
        tbl.column('measure_id',size='22', name_long='!![en]measure',validate_notnull=True
                    ).relation('measure.id', relation_name='cargo_lu_measure', mode='foreignkey', onDelete='raise')
        tbl.column('description', name_short='!![en]Description')
        tbl.column('description_it', name_short='!![en]Description IT')
        tbl.column('cargo_type_id',size='22',name_short='!![en]Cargo type').relation('cargo_type.id',relation_name='cargotype', mode='foreignkey', onDelete='raise')
        tbl.column('extra_description_cp', name_short='!![en]Extra Description CP')
        tbl.column('operation', name_short='operation', values='U:Unloading,L:Loading',validate_notnull=True)
        tbl.column('foreign_cargo', dtype='T', name_short='!![en]Foreign cargo',validate_notnull=True)
        tbl.column('place_origin_goods',size='22',name_short='!![en]Place origin goods').relation('unlocode.place.id',
                                            relation_name='origingoods', mode='foreignkey', onDelete='raise')
        tbl.column('place_dest_goods',size='22',name_short='!![en]Place destination goods').relation('unlocode.place.id',
                                            relation_name='destgoods', mode='foreignkey', onDelete='raise') 
        tbl.aliasColumn('lastport','@arrival_id.@last_port.citta_nazione', name_long='!![en]Last port')
        tbl.aliasColumn('nextport','@arrival_id.@next_port.citta_nazione', name_long='!![en]Next port')
        
        tbl.formulaColumn('cargo_arr',"'-' || COALESCE(@measure_id.description,'') || ' ' || COALESCE($quantity,0) || ' ' || COALESCE($description || '<br>','') ")
        tbl.formulaColumn('cargo_lu_en', """CASE WHEN $operation = 'L' THEN '-Loading cargo: ' || ' ' || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br>' 
                                            WHEN $operation = 'U' THEN '-Unloading cargo: ' || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br>' ELSE 'NIL' END """,
                            dtype='T', name_long='Carico L/U')
        tbl.formulaColumn('cargo_descr', """CASE WHEN $operation = 'L' THEN '-Loading cargo: ' || ' ' || @measure_id.description || ' ' || $quantity || ' ' || $description || ' - Shippers: ' || @shipper_id.name || ' - ' 
                                            WHEN $operation = 'U' THEN '-Unloading cargo: ' || @measure_id.description || ' ' || $quantity || ' ' || $description || ' - Receivers: ' || @receiver_id.name || ' - ' ELSE 'NIL' END """,
                            dtype='T', name_long='Carico L/U shiprec')
        tbl.formulaColumn('cargo_sof', """CASE WHEN $operation = 'L' THEN '-Loading cargo: ' || coalesce('BL no.' || $bln, '') || ' ' || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br>' 
                                            WHEN $operation = 'U' THEN '-Unloading cargo: ' || coalesce('BL no.' || $bln, '') || ' ' || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br>' ELSE 'NIL' END """,
                            dtype='T', name_long='Carico Sof')
        tbl.formulaColumn('cargo_lu_en_ita', """CASE WHEN $operation = 'L' THEN '-Carico da imbarcare / Loading cargo: ' || ' ' || @measure_id.description || ' ' || $quantity || ' ' || $description_it || '<br>' 
                                            WHEN $operation = 'U' THEN '-Carico da sbarcare / Unloading cargo: ' || @measure_id.description || ' ' || to_char($quantity,:df) || ' ' || $description_it || '<br>' ELSE 'Nessun carico da movimentare' END """,
                            var_df='999999D999',dtype='T', name_long='Carico L/U ITA')
        tbl.formulaColumn('ship_rec', "coalesce('s: '|| @shipper_id.name,'') || coalesce(' - r: ' || @receiver_id.name,'')")
        tbl.formulaColumn('ship_or_rec', """CASE WHEN $operation = 'L' THEN 'Shipper/Caricatore: ' || @shipper_id.name WHEN $operation = 'U' THEN 'Receiver/Ricevitore: ' || @receiver_id.name ELSE '' END """,
                                        dtype='T', name_long='Ship or Rec')
        tbl.formulaColumn('shiprec', """CASE WHEN $operation = 'L' THEN @shipper_id.name WHEN $operation = 'U' THEN @receiver_id.name ELSE '' END """,
                                        dtype='T', name_long='ShipRec')
        tbl.formulaColumn('shiprec_sof', """CASE WHEN $operation = 'L' THEN $shipper_id WHEN $operation = 'U' THEN $receiver_id ELSE '' END """,
                                        dtype='T', name_long='ShipRec_sof')
        tbl.formulaColumn('tot_cargo',select=dict(table='shipsteps.cargo_unl_load',
                                                columns='SUM($quantity)',
                                                where='$arrival_id=#THIS.@arrival_id.id'),
                                    dtype='N',name_long='!![en]Cargo total', format='#,###.000')
        tbl.formulaColumn('cargo_ship_rec', """CASE WHEN $operation = 'L' THEN '-Loading cargo: ' || coalesce(' BL no. ' || $bln || ' - ',' ') || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br> Shippers: ' || @shipper_id.name || '<br>' 
                                            WHEN $operation = 'U' THEN '-Unloading cargo: ' || coalesce(' BL no. ' || $bln || ' - ',' ') || @measure_id.description || ' ' || $quantity || ' ' || $description || '<br> Receivers: ' || @receiver_id.name || '<br>' ELSE 'NIL' END """,
                            dtype='T', name_long='Carico L/U shiprec')
        tbl.formulaColumn('tip_cargo_dogana',"""CASE WHEN $operation = 'U' and $foreign_cargo = 'True' THEN 'Merce estera da importare'
                                                WHEN $operation = 'U' and $foreign_cargo = 'False' THEN 'Merce scortata da T2L' ELSE '' END""")
        tbl.formulaColumn('sof_shiprec', """CASE WHEN $operation = 'L' THEN 'Shippers' 
                                            WHEN $operation = 'U' THEN 'Receivers' ELSE '' END """,
                            dtype='T', name_long='sof_shiprec')
        #tbl.aliasColumn('agency_id','@arrival_id.agency_id')

    def trigger_onUpdated(self, record=None, old_record=None):
        if self.currentTrigger.parent:
            return

        # Controllo che sia cambiata effettivamente la quantità
        if old_record and old_record.get('quantity') == record.get('quantity'):
            return
        cargo_id = record.get('id')
        if cargo_id:
            self.aggiornaSofDaCargo(cargo_id)

    def aggiornaSofDaCargo(self, cargo_id=None):

        if not cargo_id:
            return
    
        tbl_sof_cargo = self.db.table('shipsteps.sof_cargo')
        tbl_sof = self.db.table('shipsteps.sof')
    
        # Recupero tutti i SOF collegati a questo cargo
        rows = tbl_sof_cargo.query(
            columns='$sof_id',
            where='$cargo_unl_load_id=:cargo_id',
            cargo_id=cargo_id
        ).fetch()
    
        sof_ids = set()
    
        for row in rows:
            sof_id = row['sof_id']
            if sof_id:
                sof_ids.add(sof_id)
    
        # Aggiorno il totale di ogni SOF interessato
        for sof_id in sof_ids:
            self.db.deferToCommit(
                tbl_sof.aggiornaTotCargo,
                sof_id=sof_id,
                _deferredId=sof_id
            )
