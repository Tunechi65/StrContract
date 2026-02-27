# v0.1.0
# { "Depends": "py-genlayer:latest" }

# Advanced GenLayer Intelligent Storage Contract

from genlayer import *

class IntelligentIPFSStorage(gl.Contract):

    def __init__(self):
        # address -> list of records
        self.user_records = {}

        # storage fee (can be updated later)
        self.storage_fee = 1  # example: 1 token

        # token used for payment
        self.token = "GEN"

    # -----------------------------
    # Internal helper
    # -----------------------------
    def _add_record(self, user, cid):
        if user not in self.user_records:
            self.user_records[user] = []

        self.user_records[user].append({
            "cid": cid,
            "timestamp": block.timestamp
        })

    # -----------------------------
    # AI validation (GenLayer feature)
    # -----------------------------
    def _ai_validate(self, cid: str) -> bool:
        # Example intelligent validation
        # GenLayer allows LLM-powered contract reasoning
        result = ai.run(
            prompt=f"Validate if this IPFS CID looks valid and safe: {cid}",
            temperature=0
        )

        return "valid" in result.lower()

    # -----------------------------
    # Store IPFS CID with payment
    # -----------------------------
    @gl.public.view
    def store_cid(self, cid: str):
        assert len(cid) > 10, "Invalid CID length"

        # AI validation
        assert self._ai_validate(cid), "AI validation failed"

        # Token payment
        token.transfer_from(
            sender=msg.sender,
            receiver=self.address,
            amount=self.storage_fee,
            token=self.token
        )

        # Store record
        self._add_record(msg.sender, cid)

        emit("CIDStored", {
            "user": msg.sender,
            "cid": cid,
            "timestamp": block.timestamp
        })

    # -----------------------------
    # Get my records
    # -----------------------------
    @gl.public.view
    def get_my_records(self):
        return self.user_records.get(msg.sender, [])

    # -----------------------------
    # Get records by address
    # -----------------------------
    @gl.public.view
    def get_records(self, user: str):
        return self.user_records.get(user, [])

    # -----------------------------
    # Admin: update storage fee
    # -----------------------------
    @gl.public.write
    def set_storage_fee(self, new_fee: int):
        assert msg.sender == self.owner, "Only owner"
        self.storage_fee = new_fee

    # -----------------------------
    # Admin: withdraw collected fees
    # -----------------------------
    @gl.public.view
    def withdraw(self, amount: int):
        assert msg.sender == self.owner, "Only owner"

        token.transfer(
            sender=self.address,
            receiver=self.owner,
            amount=amount,
            token=self.token
        )

# from genlayer import *

# class StorageContract(gl.Contract):

#     def __init__(self):
#         # Mapping: address -> record
#         self.records = {}

#     # Store new data
#     @gl.public.write
#     def store_data(self, data: str):
#         assert len(data) > 0, "Data cannot be empty"

#         self.records[msg.sender] = {
#             "data": data,
#             "timestamp": block.timestamp,
#             "owner": msg.sender
#         }

#         emit("DataStored", {
#             "user": msg.sender,
#             "data": data,
#             "timestamp": block.timestamp
#         })

#     # Update existing data
#     @gl.public.view
#     def update_data(self, new_data: str):
#         assert msg.sender in self.records, "No existing record"
#         assert len(new_data) > 0, "Data cannot be empty"

#         self.records[msg.sender]["data"] = new_data
#         self.records[msg.sender]["timestamp"] = block.timestamp

#         emit("DataUpdated", {
#             "user": msg.sender,
#             "new_data": new_data,
#             "timestamp": block.timestamp
#         })

#     # Get caller's data
#     @gl.public.view
#     def get_my_data(self):
#         assert msg.sender in self.records, "No data found"
#         record = self.records[msg.sender]
#         return record["data"], record["timestamp"]

#     # Get data by address
#     @gl.public.view
#     def get_data_by_address(self, user: str):
#         assert user in self.records, "No data found"
#         record = self.records[user]
#         return record["data"], record["timestamp"]
