from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ItemModel, StoreModel
from schemas import ItemSchema, ItemUpdateSchema

blp = Blueprint("items", __name__, description="Operations on items")


@blp.route("/item")
class ItemList(MethodView):
    @blp.response(200, ItemSchema(many=True))
    def get(self):
        """Get all items"""
        return ItemModel.query.all()

    @jwt_required()
    @blp.arguments(ItemSchema)
    @blp.response(201, ItemSchema)
    def post(self, item_data):
        """Create a new item"""
        # Check if store exists
        store = StoreModel.query.get(item_data["store_id"])
        if not store:
            abort(404, message="Store not found")
        
        item = ItemModel(**item_data)
        
        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while creating the item")
        
        return item


@blp.route("/item/<int:item_id>")
class Item(MethodView):
    @blp.response(200, ItemSchema)
    def get(self, item_id):
        """Get a specific item by ID"""
        item = ItemModel.query.get_or_404(item_id)
        return item

    @jwt_required()
    @blp.arguments(ItemUpdateSchema)
    @blp.response(200, ItemSchema)
    def put(self, item_data, item_id):
        """Update an existing item"""
        item = ItemModel.query.get_or_404(item_id)
        
        # If updating store_id, check if new store exists
        if "store_id" in item_data:
            store = StoreModel.query.get(item_data["store_id"])
            if not store:
                abort(404, message="Store not found")
            item.store_id = item_data["store_id"]
        
        if "name" in item_data:
            item.name = item_data["name"]
        if "price" in item_data:
            item.price = item_data["price"]
        
        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while updating the item")
        
        return item

    @jwt_required()
    @blp.response(204)
    def delete(self, item_id):
        """Delete an item"""
        item = ItemModel.query.get_or_404(item_id)
        
        try:
            db.session.delete(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while deleting the item")
        
        return {"message": "Item deleted"}


@blp.route("/store/<int:store_id>/item")
class StoreItems(MethodView):
    @blp.response(200, ItemSchema(many=True))
    def get(self, store_id):
        """Get all items in a specific store"""
        store = StoreModel.query.get_or_404(store_id)
        return store.items.all()