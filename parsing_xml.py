import logging
import os
from collections import defaultdict

import psycopg2 as psycopg2
from dotenv import load_dotenv
from psycopg2 import sql

from lxml import etree


load_dotenv(dotenv_path='DB.env')


def get_db_connection():
    try:
        return psycopg2.connect(
            host=os.getenv('DB_HOST'),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            port=os.getenv('DB_PORT', '5432')
        )
    except Exception as e:
        logging.error(f"Ошибка подключения к БД: {e}")
        raise


def parse_boreholes(data):
    try:
        root = etree.fromstring(data.encode('windows-1251') if isinstance(data, str) else data)
    except Exception as e:
        logging.error(f"Error parsing XML: {e}")
        return {}

    blocks_xml = root.find('.//Block')
    if blocks_xml is None:
        print('Error: No Blocks data found in XML')
        return {}

    block_id = blocks_xml.get('ID')
    block_name = blocks_xml.get('Name')

    if not block_id or not block_name:
        logging.error("Error: Block ID or Name is missing in XML")
        return {}

    boreholes_xml = root.find('.//BoreHoles')
    if boreholes_xml is None:
        print('Error: No BoreHoles data found in XML')
        return {}

    boreholes_data = []
    name_list = []

    for hole in boreholes_xml.findall('H'):
        attrs = hole.attrib
        hole_data = {
            'BoreholeID': attrs.get('ID'),
            'BlockID': block_id,
            'BlockName': block_name
        }

        for attr in attrs:
            value = attrs.get(attr) if attrs.get(attr) is not None else None
            if value and attr in ['T', 'PairedType', 'PairedNumber', 'UseDrillingEnergy', 'GPSAccuracy', 'Source',
                                  'HoleChargeType', 'HoleMarkerFlag', 'HoleMarkerFlagName', 'HoleKind',
                                  'HolePrintAngleNote', 'ElectronicDelayRouteIndex']:
                hole_data[attr] = int(value)
            elif value and attr in ['Length', 'InitiatialLength', 'Diameter', 'Space', 'Overboring', 'Angle',
                                    'Azimuth', 'X', 'Y', 'Z', 'CrushEnergy', 'DrillingEnergy', 'BlastedZone',
                                    'BottomResistance', 'WaterLevel', 'ResistanceDist', 'ResistanceX', 'ResistanceY',
                                    'BlastTime', 'TotalBlastTime', 'HoleSpacing', 'RowSpacing', 'SpecificConsumption']:
                hole_data[attr] = float(value)
            elif value and attr in ['Name', 'Name1', 'RowID', 'RockID', 'ChargeTemplateID', 'KobusID']:
                hole_data[attr] = value

        name_list.append(hole_data['Name'])
        boreholes_data.append(hole_data)

    name_counts = defaultdict(int)
    for name in name_list:
        name_counts[name] += 1

    duplicates = [name for name, count in name_counts.items() if count > 1]
    uniques = [name for name, count in name_counts.items() if count == 1]

    logging.info(f"Total boreholes parsed: {len(boreholes_data)}")
    logging.info(f"Unique names: {len(uniques)}")
    logging.info(f"Unique: {uniques}")
    logging.info(f"Duplicate names: {len(duplicates)}")

    return boreholes_data


def parse_block_info(data):
    try:
        root = etree.fromstring(data.encode('windows-1251') if isinstance(data, str) else data)
    except Exception as e:
        logging.error(f"Error parsing XML for block info: {e}")
        return None, None

    block_xml = root.find('.//Block')
    if block_xml is None:
        logging.error("No Block element found in XML")
        return None, None

    rock_xml = root.find('.//Rocks/Rock')
    if rock_xml is None:
        logging.warning("No Rock information found in XML")

    # For BlockInfo table
    block_info = {
        'BlockID': block_xml.get('ID'),
        'BlockName': block_xml.get('Name'),
        'CrushEnergy': float(block_xml.get('CrushEnergy')) if block_xml.get('CrushEnergy') else None,
        'HolesSpace': int(block_xml.get('DefaultHolesSpace')) if block_xml.get('DefaultHolesSpace') else None,
        'RowsDistance': int(block_xml.get('DefaultRowsDistance')) if block_xml.get('DefaultRowsDistance') else None,
        'HorizonName': block_xml.get('HorizonName'),
        'TopLevel': float(block_xml.get('TopLevel')) if block_xml.get('TopLevel') else None,
        'HolesNumber': int(block_xml.get('HolesNumber')) if block_xml.get('HolesNumber') else None,
        'TotalHolesLength': float(block_xml.get('TotalHolesLength')) if block_xml.get('TotalHolesLength') else None,
        'RockID': block_xml.get('RockID') if block_xml.get('RockID') else None,
        'RockName': rock_xml.get('RockName') if rock_xml is not None and rock_xml.get('RockName') else None,
        'RockRigity': float(rock_xml.get('RockRigity')) if rock_xml is not None and rock_xml.get('RockRigity') else None,
        'RockDensity': float(rock_xml.get('RockDensity')) if rock_xml is not None and rock_xml.get('RockDensity') else None
    }

    logging.info(f"block_info: {block_info}")

    return block_info


def parse_relief_data(data):
    try:
        root = etree.fromstring(data.encode('windows-1251') if isinstance(data, str) else data)
    except Exception as e:
        logging.error(f"Error parsing XML for relief data: {e}")
        return None, None

    block_xml = root.find('.//Block')
    if block_xml is None:
        logging.error("No Block element found in XML")
        return None, None

    block_id = block_xml.get('ID')

    relief_items = []
    relief_points = []

    relief_items_xml = root.find('.//ReliefItems')
    if relief_items_xml is None:
        logging.warning("No ReliefItems found in XML")
        return None, None

    for item in relief_items_xml.findall('RI'):
        item_id = item.get('ID')
        type_id = item.get('TID')
        points = item.find('Points')
        
        if points is None or len(points) == 0:
            continue
            
        # Get Z level from first point
        first_point = points[0]
        z_level = float(first_point.get('Z')) if first_point.get('Z') else None
        
        relief_items.append({
            'BlockID': block_id,
            'ItemID': item_id,
            'TID': type_id,
            'Z_Level': z_level
        })
        
        for i, point in enumerate(points):
            relief_points.append({
                'ItemID': item_id,
                'X': float(point.get('X')) if point.get('X') else None,
                'Y': float(point.get('Y')) if point.get('Y') else None,
                'Z': float(point.get('Z')) if point.get('Z') else None,
                'PointOrder': i
            })

    logging.info(f"Parsed {len(relief_items)} relief items and {len(relief_points)} relief points")
    return relief_items, relief_points


def save_to_db(boreholes_data, block_info=None, relief_items=None, relief_points=None):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Save to BlockInfo table
        if block_info:
            check_block_query = sql.SQL('SELECT "BlockID" FROM "BlockInfo" WHERE "BlockID" = {}').format(
                sql.Placeholder()
            )
            cursor.execute(check_block_query, (block_info['BlockID'],))
            exists_flag = cursor.fetchone()

            columns = []
            values = []
            for key, value in block_info.items():
                if value is not None:
                    columns.append(sql.Identifier(key))
                    values.append(value)

            if exists_flag:
                update_query = sql.SQL('UPDATE "BlockInfo" SET {} WHERE "BlockID" = %s').format(
                    sql.SQL(', ').join(
                        sql.SQL('{} = %s').format(col) for col in columns
                    ))
                cursor.execute(update_query, values + [block_info['BlockID']])
                # logging.info(f"Updated BlockInfo for ID: {block_info['BlockID']}")
            else:
                insert_query = sql.SQL('INSERT INTO "BlockInfo" ({}) VALUES ({})').format(
                    sql.SQL(', ').join(columns),
                    sql.SQL(', ').join([sql.Placeholder()] * len(columns)))
                cursor.execute(insert_query, values)
                logging.info(f"Inserted new BlockInfo for ID: {block_info['BlockID']}")

        # Save to Boreholes table
        for data in boreholes_data:
            check_query = sql.SQL('SELECT "BoreholeID" FROM "Boreholes" WHERE "BoreholeID" = {} AND "BlockID" = {}').format(
                sql.Placeholder(), sql.Placeholder()
            )
            cursor.execute(check_query, (data['BoreholeID'], data['BlockID']))
            exists_flag = cursor.fetchone()

            columns = []
            values = []
            for key, value in data.items():
                if value is not None:
                    columns.append(sql.Identifier(key))
                    values.append(value)

            if exists_flag:
                update_query = sql.SQL('UPDATE "Boreholes" SET {} WHERE "BoreholeID" = %s AND "BlockID" = %s').format(
                    sql.SQL(', ').join(
                        sql.SQL('{} = %s').format(col) for col in columns
                    )
                )
                cursor.execute(update_query, values + [data['BoreholeID']] + [data['BlockID']])
                # logging.info(f"Updated borehole ID: {data['BoreholeID']} in block {data['BlockID']}")
            else:
                insert_query = sql.SQL('INSERT INTO "Boreholes" ({}) VALUES ({})').format(
                    sql.SQL(', ').join(columns),
                    sql.SQL(', ').join([sql.Placeholder()] * len(columns)))
                cursor.execute(insert_query, values)
                # logging.info(f"Inserted new borehole with ID: {data['BoreholeID']} in block {data['BlockID']}")

        # Save to Boreholes3D table
        for data in boreholes_data:
            check_query = sql.SQL('SELECT "HoleID" FROM "Boreholes3D" WHERE "HoleID" = {}').format(
                sql.Placeholder()
            )
            cursor.execute(check_query, (data['BoreholeID'],))
            exists_flag = cursor.fetchone()

            borehole_3d_data = {
                'HoleID': data['BoreholeID'],
                'T': data.get('T'),
                'Name': data.get('Name'),
                'RowID': data.get('RowID'),
                'Length': data.get('Length'),
                'Diameter': data.get('Diameter'),
                'Angle': data.get('Angle'),
                'Azimuth': data.get('Azimuth'),
                'X': data.get('X'),
                'Y': data.get('Y'),
                'Z': data.get('Z'),
                'CrushEnergy': data.get('CrushEnergy'),
                'BlockID': data['BlockID']
            }

            columns = []
            values = []
            for key, value in borehole_3d_data.items():
                if value is not None:
                    columns.append(sql.Identifier(key))
                    values.append(value)

            if exists_flag:
                update_query = sql.SQL('UPDATE "Boreholes3D" SET {} WHERE "HoleID" = %s').format(
                    sql.SQL(', ').join(
                        sql.SQL('{} = %s').format(col) for col in columns
                    )
                )
                cursor.execute(update_query, values + [data['BoreholeID']])
                # logging.info(f"Updated Boreholes3D for ID: {data['BoreholeID']}")
            else:
                insert_query = sql.SQL('INSERT INTO "Boreholes3D" ({}) VALUES ({})').format(
                    sql.SQL(', ').join(columns),
                    sql.SQL(', ').join([sql.Placeholder()] * len(columns)))
                cursor.execute(insert_query, values)
                # logging.info(f"Inserted new Boreholes3D for ID: {data['BoreholeID']}")

        # Save to ReliefItems and ReliefPoints tables
        if relief_items and relief_points:
            for item in relief_items:
                check_item_query = sql.SQL('SELECT "ItemID" FROM "ReliefItems" WHERE "ItemID" = {}').format(
                    sql.Placeholder()
                )
                cursor.execute(check_item_query, (item['ItemID'],))
                exists_flag = cursor.fetchone()

                columns = []
                values = []
                for key, value in item.items():
                    if value is not None:
                        columns.append(sql.Identifier(key))
                        values.append(value)

                if exists_flag:
                    update_query = sql.SQL('UPDATE "ReliefItems" SET {} WHERE "ItemID" = %s').format(
                        sql.SQL(', ').join(
                            sql.SQL('{} = %s').format(col) for col in columns
                        ))
                    cursor.execute(update_query, values + [item['ItemID']])
                    # logging.info(f"Updated relief item ID: {item['ItemID']}")
                else:
                    insert_query = sql.SQL('INSERT INTO "ReliefItems" ({}) VALUES ({})').format(
                        sql.SQL(', ').join(columns),
                        sql.SQL(', ').join([sql.Placeholder()] * len(columns)))
                    cursor.execute(insert_query, values)
                    # logging.info(f"Inserted new relief item with ID: {item['ItemID']}")

                # Save points for this item
                item_points = [p for p in relief_points if p['ItemID'] == item['ItemID']]
                for point in item_points:
                    check_point_query = sql.SQL('''
                        SELECT "ID" FROM "ReliefPoints" 
                        WHERE "ReliefItemID" = %s AND "PointOrder" = %s
                    ''')
                    cursor.execute(check_point_query, (item['ItemID'], point['PointOrder']))
                    point_exists = cursor.fetchone()

                    point_data = {
                        'ReliefItemID': item['ItemID'],
                        'X': point['X'],
                        'Y': point['Y'],
                        'Z': point['Z'],
                        'PointOrder': point['PointOrder']
                    }

                    columns = []
                    values = []
                    for key, value in point_data.items():
                        if value is not None:
                            columns.append(sql.Identifier(key))
                            values.append(value)

                    if point_exists:
                        update_query = sql.SQL('UPDATE "ReliefPoints" SET {} WHERE "ID" = %s').format(
                            sql.SQL(', ').join(
                                sql.SQL('{} = %s').format(col) for col in columns
                            )
                        )
                        cursor.execute(update_query, values + [point_exists[0]])
                    else:
                        insert_query = sql.SQL('INSERT INTO "ReliefPoints" ({}) VALUES ({})').format(
                            sql.SQL(', ').join(columns),
                            sql.SQL(', ').join([sql.Placeholder()] * len(columns)))
                        cursor.execute(insert_query, values)

        conn.commit()
        logging.info("Successfully saved all data to database")

    except Exception as e:
        logging.error(f"Database error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, filename="log.log", filemode="w")

    try:
        with open('data.xml', 'rb') as file:
            data_xml = file.read()

        boreholes = parse_boreholes(data_xml)
        block_info = parse_block_info(data_xml)
        relief_items, relief_points = parse_relief_data(data_xml)

        if boreholes or block_info or relief_items:
            save_to_db(boreholes, block_info, relief_items, relief_points)
        else:
            logging.warning("No data found or processed")

    except Exception as e:
        logging.error(f"Error in main execution: {e}")