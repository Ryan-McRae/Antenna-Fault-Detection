"""Sets up the tables, makes the split and gets the data back out.

All of the work is done in SQL. Python only sends the queries.
"""

from src.utils import dbman


def drop_tables():
    """Drop all the tables we make, so that we can start fresh.

    The original dataset table is left alone.
    """
    queries = ["""
    drop table if exists temp_set
    """,
    """
    drop table if exists train
    """,
    """
    drop table if exists test
    """,
    """
    drop table if exists val
    """,
    """
    drop table if exists split_fault
    """,
    ]
    q = dbman.n_create(queries=queries)
    if q:
        print("Dropped tables!")
    else:
        print("Something went wrong!")

def create_tables():
    """Make the empty train, test and val tables.

    Any old ones are dropped first. This also makes temp_set, which is a copy of
    the dataset, so that we never work on the original.

    Run ttv_split after this to fill the tables.
    """

    drop_tables()

    queries = ["""
    create table temp_set as 
        select * from dataset
    """,
    """
    create table train as 
        select * from temp_set
        with no data
    """,
    """
    create table test as 
        select * from temp_set
        with no data
    """,
    """
    create table val as 
        select * from temp_set
        with no data
    """
    ]
    q = dbman.n_create(queries=queries)
    if q:
        print("Completed")
    else:
        print("Failed")

def ttv_split(pcts:list=[70,20,10],
              y:list=[0,1,2,3,4,5]):
    """Split the data into the train, test and val tables.

    Each fault type is split separately, so that all of them end up in every table.
    The id of each row is hashed into a bucket from 0 to 99, and the bucket decides
    which table the row goes to. This means we get the same split every time.

    Run create_tables before this, otherwise the rows get added a second time.

    Args:
        pcts: The rough percentages for train, test and val, in that order.
        y: The fault types to split.
    """

    tables = ["train","test","val"]

    for _, val in enumerate(y):
        query = f"""
        create table split_fault as 
            select
                id, "S11 (dB)", "VSWR", "Gain (dBi)", "Eff (%)", "BW (MHz)", 
                "Z_Real (Ohms)", "Z_Imag (Ohms)", "Status", "Fault_Type",
                abs(hashtext(id::text)) % 100 as bucket
            from temp_set ts
            where ts."Fault_Type" = {val}
            order by abs(hashtext(id::text)) % 100
        """
        dbman.create(query=query)

        for i, split_type in enumerate(tables):
            if i == 0:
                cond = f"< {pcts[0]}"
            elif i == 1:
                cond = f"between {pcts[0]} and {(pcts[0]+pcts[1])}"
            else:
                cond = f"> {100 - pcts[2]}"
            query = f"""
                insert into {split_type}
                    select id, "S11 (dB)","VSWR","Gain (dBi)","Eff (%)","BW (MHz)","Z_Real (Ohms)","Z_Imag (Ohms)","Status","Fault_Type"
                    from split_fault sf
                    where sf.bucket {cond}
                """
            dbman.create(query=query)

        dbman.create(query="""drop table split_fault""")

def group_wise_comparison():
    """Get the average of each feature for each fault type.

    This only uses the training set.

    Returns:
        A DataFrame with one row per fault type and one column per feature.
    """
    query = """
    select 
            t."Fault_Type" as fault_type,
            avg(t."S11 (dB)") as s11_mean,
            avg(t."BW (MHz)") as bw_mean,
            avg(t."Eff (%)") as eff_mean,
            avg(t."Gain (dBi)") as gain_mean,
            avg(t."VSWR") as vswr_mean,
            avg(t."Z_Imag (Ohms)") as z_imag_mean,
            avg(t."Z_Real (Ohms)") as z_real_mean
    from train t 
    group by t."Fault_Type"
    order by t."Fault_Type"
    """
    df = dbman.extract(query=query)

    return df.set_index("fault_type")

def get_table(table:str="train"):
    """Get a whole table from the database.

    Args:
        table: The name of the table, for example train, test or val.

    Returns:
        A DataFrame with every row in the table.
    """
    q = f"""
    select *
    from {table}
    """
    return dbman.extract(query=q)
