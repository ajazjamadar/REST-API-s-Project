from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from db import db   
from models import TagModel, StoreModel, ItemModel
from schemas import TagsSchema, ItemSchema

blp = Blueprint("tags", __name__, description="Operations on tags")


@blp.route("/store/<int:store_id>/tag")
class TagsInStore(MethodView):
    @blp.response(200, TagsSchema(many=True))
    def get(self, store_id):
        """Get all tags for a specific store"""
        store = StoreModel.query.get_or_404(store_id)
        return store.tags.all()

    @jwt_required()
    @blp.arguments(TagsSchema)
    @blp.response(201, TagsSchema)
    def post(self, tag_data, store_id):
        """Create a new tag for a specific store"""
        # Validate store exists
        store = StoreModel.query.get_or_404(store_id)
        
        # Create tag
        tag = TagModel(**tag_data, store_id=store.id)
        
        try:
            db.session.add(tag)
            db.session.commit()
        except IntegrityError:
            abort(400, message="A tag with that name already exists")
        except SQLAlchemyError:
            abort(500, message="An error occurred while creating the tag")
        
        return tag


@blp.route("/tag/<int:tag_id>")
class Tag(MethodView):
    @blp.response(200, TagsSchema)
    def get(self, tag_id):
        """Get a specific tag by ID"""
        tag = TagModel.query.get_or_404(tag_id)
        return tag

    @jwt_required()
    @blp.arguments(TagsSchema)
    @blp.response(200, TagsSchema)
    def put(self, tag_data, tag_id):
        """Update a tag"""
        tag = TagModel.query.get_or_404(tag_id)
        
        # Update only the name (store_id shouldn't be changed)
        if "name" in tag_data:
            tag.name = tag_data["name"]
        
        try:
            db.session.commit()
        except IntegrityError:
            abort(400, message="A tag with that name already exists")
        except SQLAlchemyError:
            abort(500, message="An error occurred while updating the tag")
        
        return tag

    @jwt_required()
    @blp.response(204)
    def delete(self, tag_id):
        """Delete a tag"""
        tag = TagModel.query.get_or_404(tag_id)
        
        try:
            db.session.delete(tag)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while deleting the tag")
        
        return {"message": "Tag deleted"}


@blp.route("/item/<int:item_id>/tag/<int:tag_id>")
class LinkTagsToItem(MethodView):
    @jwt_required()
    @blp.response(201, TagsSchema)
    def post(self, item_id, tag_id):
        """Link a tag to an item"""
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)
        
        # Check if tag and item belong to the same store
        if item.store_id != tag.store_id:
            abort(400, message="Item and tag must belong to the same store")
        
        # Check if already linked
        if tag in item.tags.all():
            abort(400, message="Tag is already linked to this item")
        
        try:
            item.tags.append(tag)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while linking the tag to the item")
        
        return tag
    
    @jwt_required()
    @blp.response(204)
    def delete(self, item_id, tag_id):
        """Unlink a tag from an item"""
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)
        
        # Check if tag is linked to item
        if tag not in item.tags.all():
            abort(404, message="Tag is not linked to this item")
        
        try:
            item.tags.remove(tag)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occurred while unlinking the tag from the item")
        
        return {"message": "Tag unlinked from item"}


@blp.route("/item/<int:item_id>/tag")
class ItemTags(MethodView):
    @blp.response(200, TagsSchema(many=True))
    def get(self, item_id):
        """Get all tags for a specific item"""
        item = ItemModel.query.get_or_404(item_id)
        return item.tags.all()