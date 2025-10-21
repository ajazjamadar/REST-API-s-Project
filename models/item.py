from db import db


class ItemModel(db.Model):
    __tablename__ = "items"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    price = db.Column(db.Float(precision=2), nullable=False)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"), nullable=False)
    
    store = db.relationship("StoreModel", back_populates="items")
    tags = db.relationship("TagModel", secondary="item_tags", back_populates="items", lazy="dynamic")
    
    def __repr__(self):
        return f"<ItemModel(id={self.id}, name={self.name}, price={self.price}, store_id={self.store_id})>"