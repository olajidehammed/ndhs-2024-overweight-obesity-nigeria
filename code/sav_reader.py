"""
Minimal pure-Python SPSS .sav (system file) reader.
Supports: standard bytecode compression, long variable names (rec7 subtype 13),
value labels, variable records. Built specifically to extract a subset of
numeric variables from a DHS individual recode file.
"""
import struct
import sys

class SavReader:
    def __init__(self, path):
        self.path = path
        self.f = open(path, 'rb')
        self.var_records = []      # list of dicts: name, width (0=numeric,>0 str len), n_segments
        self.long_names = {}       # short_name -> long_name
        self.value_labels = {}     # var short_name -> {value: label}
        self._parse_header()
        self._parse_dictionary()
        self._build_case_layout()

    def _parse_header(self):
        f = self.f
        rec_type = f.read(4)
        assert rec_type == b'$FL2', f"unexpected rec type {rec_type}"
        self.prod_name = f.read(60)
        layout_code, nominal_case_size, compression_switch, weight_var_idx, ncases = struct.unpack('<5i', f.read(20))
        bias, = struct.unpack('<d', f.read(8))
        creation_date = f.read(9)
        creation_time = f.read(8)
        file_label = f.read(64)
        padding = f.read(3)
        self.layout_code = layout_code
        self.nominal_case_size = nominal_case_size
        self.compression_switch = compression_switch
        self.weight_var_idx = weight_var_idx
        self.ncases_hdr = ncases
        self.bias = bias

    def _read_var_record(self):
        f = self.f
        # already consumed the rec_type=2 tag before calling
        type_code, has_label, n_missing, print_fmt, write_fmt = struct.unpack('<5i', f.read(20))
        name_raw = f.read(8)
        name = name_raw.decode('latin1').strip()
        label = None
        if has_label:
            label_len, = struct.unpack('<i', f.read(4))
            label_bytes = f.read(label_len)
            label = label_bytes.decode('latin1', errors='replace')
            pad = (4 - (label_len % 4)) % 4
            f.read(pad)
        missing_vals = []
        if n_missing != 0:
            n_read = abs(n_missing)
            for _ in range(n_read):
                v, = struct.unpack('<d', f.read(8))
                missing_vals.append(v)
        return {'type_code': type_code, 'name': name, 'label': label, 'missing': missing_vals}

    def _parse_dictionary(self):
        f = self.f
        self.var_records = []
        self.value_label_sets = []  # list of (dict{value:label}, [var_indices])
        pending_value_labels = None

        while True:
            tag = f.read(4)
            if len(tag) < 4:
                break
            rec_type, = struct.unpack('<i', tag)
            if rec_type == 2:
                vr = self._read_var_record()
                self.var_records.append(vr)
            elif rec_type == 3:
                # value label record
                n_labels, = struct.unpack('<i', f.read(4))
                labels = {}
                for _ in range(n_labels):
                    val, = struct.unpack('<d', f.read(8))
                    label_len_raw, = struct.unpack('<B', f.read(1))
                    total = label_len_raw + 1  # includes the length byte itself in the 8-byte-aligned block
                    pad_total = ((total + 7) // 8) * 8
                    label_bytes = f.read(pad_total - 1)
                    label = label_bytes[:label_len_raw].decode('latin1', errors='replace')
                    labels[val] = label
                pending_value_labels = labels
            elif rec_type == 4:
                # variable index record - applies pending_value_labels to these var indices (1-based into var_records incl continuation)
                n_vars, = struct.unpack('<i', f.read(4))
                idxs = struct.unpack(f'<{n_vars}i', f.read(4 * n_vars))
                self.value_label_sets.append((pending_value_labels, idxs))
                pending_value_labels = None
            elif rec_type == 6:
                n_lines, = struct.unpack('<i', f.read(4))
                f.read(80 * n_lines)
            elif rec_type == 7:
                subtype, size, count = struct.unpack('<3i', f.read(12))
                data_len = size * count
                data = f.read(data_len)
                if subtype == 13:
                    # long variable names: "SHORT=LONG\tSHORT2=LONG2..."
                    text = data.decode('latin1', errors='replace')
                    for pair in text.split('\t'):
                        if '=' in pair:
                            short, long_ = pair.split('=', 1)
                            self.long_names[short.strip()] = long_.strip()
                elif subtype == 20:
                    pass  # encoding info, skip
                else:
                    pass
            elif rec_type == 999:
                f.read(4)  # filler
                break
            else:
                raise ValueError(f"Unknown record type {rec_type} at pos {f.tell()}")
        self.data_start = f.tell()

    def _build_case_layout(self):
        # Build ordered list of "slots": each numeric var = 1 slot (8 bytes), each string var occupies
        # ceil(width/8) slots but only the FIRST var_record of a string is a real variable; continuation
        # var_records have type_code == -1 and represent extra 8-byte segments of the same string.
        self.variables = []  # list of dict: name, long_name, type_code(0=num,>0 str width of this var), slot_index, n_slots
        slot_index = 0
        i = 0
        recs = self.var_records
        n = len(recs)
        while i < n:
            vr = recs[i]
            if vr['type_code'] == -1:
                # stray continuation without a preceding var - shouldn't happen at top level
                i += 1
                slot_index += 1
                continue
            name = vr['name']
            long_name = self.long_names.get(name, name)
            if vr['type_code'] == 0:
                self.variables.append({'name': name, 'long_name': long_name, 'is_string': False,
                                        'width': 0, 'slot': slot_index, 'missing': vr['missing']})
                slot_index += 1
                i += 1
            else:
                width = vr['type_code']
                n_slots = (width + 7) // 8
                self.variables.append({'name': name, 'long_name': long_name, 'is_string': True,
                                        'width': width, 'slot': slot_index, 'missing': vr['missing']})
                slot_index += n_slots
                i += 1
                # consume continuation records
                consumed = 1
                while consumed < n_slots and i < n and recs[i]['type_code'] == -1:
                    i += 1
                    consumed += 1
        self.total_slots = slot_index
        self.var_by_name = {v['long_name']: v for v in self.variables}
        self.var_by_short = {v['name']: v for v in self.variables}

    def var_names(self):
        return [v['long_name'] for v in self.variables]

    def iter_rows(self, wanted_vars=None):
        """
        Yields dict rows for wanted_vars (long names). If wanted_vars is None, yields all.
        Handles standard bytecode compression (compression_switch == 1).
        """
        f = self.f
        f.seek(self.data_start)
        bias = self.bias
        total_slots = self.total_slots

        if wanted_vars is None:
            wanted = self.variables
        else:
            wanted = [self.var_by_name[w] for w in wanted_vars]

        # map slot index -> variable (only for string first-slot or numeric)
        slot_to_var = {}
        for v in self.variables:
            slot_to_var[v['slot']] = v

        wanted_slots = set(v['slot'] for v in wanted)

        if self.compression_switch == 0:
            # uncompressed: each case is total_slots * 8 bytes
            while True:
                buf = f.read(total_slots * 8)
                if len(buf) < total_slots * 8:
                    break
                row = self._decode_case(buf, wanted, slot_to_var)
                yield row
        else:
            case_buf = bytearray()
            slots_filled = 0
            eof = False
            while not eof:
                opcodes = f.read(8)
                if len(opcodes) < 8:
                    break
                need_more_data = False
                for op in opcodes:
                    if op == 0:
                        continue
                    elif 1 <= op <= 251:
                        val = op - bias
                        case_buf += struct.pack('<d', val)
                        slots_filled += 1
                    elif op == 252:
                        eof = True
                        break
                    elif op == 253:
                        raw = f.read(8)
                        if len(raw) < 8:
                            eof = True
                            break
                        case_buf += raw
                        slots_filled += 1
                    elif op == 254:
                        case_buf += b'    ' * 2  # 8 spaces
                        slots_filled += 1
                    elif op == 255:
                        # system missing (numeric)
                        case_buf += struct.pack('<d', -1.7976931348623157e+308)
                        slots_filled += 1
                    if slots_filled >= total_slots:
                        row = self._decode_case(bytes(case_buf), wanted, slot_to_var)
                        yield row
                        case_buf = bytearray()
                        slots_filled = 0
                if eof:
                    break

    def _decode_case(self, buf, wanted, slot_to_var):
        row = {}
        for v in wanted:
            slot = v['slot']
            byte_off = slot * 8
            if v['is_string']:
                n_slots = (v['width'] + 7) // 8
                raw = buf[byte_off: byte_off + n_slots * 8]
                s = raw[:v['width']].decode('latin1', errors='replace').rstrip()
                row[v['long_name']] = s
            else:
                raw = buf[byte_off: byte_off + 8]
                if len(raw) < 8:
                    row[v['long_name']] = None
                    continue
                val, = struct.unpack('<d', raw)
                if val <= -1.7976931348623157e+308 * 0.99:
                    row[v['long_name']] = None
                else:
                    row[v['long_name']] = val
        return row

    def close(self):
        self.f.close()
